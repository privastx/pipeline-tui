import textwrap

from textual.app import App
from textual.widgets import Header, Footer, Static, Input, Log
from textual.containers import Container
from agent import ask


class PipelineApp(App):
    TITLE = "PipelineTUI"
    CSS = """
    Screen {
        layout: vertical;
    }

    #outer {
        layout: horizontal;
        height: 1fr;
    }

    #left {
        width: 45%;
        height: 1fr;
        layout: vertical;
        border-right: solid $primary;
    }

    #right {
        width: 55%;
        height: 1fr;
        layout: vertical;
    }

    #menu {
        height: 21;
        margin-bottom: 1;
        padding: 1;
        border: solid $primary;
        overflow-y: auto;
    }

    #input {
        width: 100%;
        margin-bottom: 1;
    }

    #output {
        height: 1fr;
        padding: 1;
        overflow-y: auto;
    }

    Log {
        background: $boost;
        padding: 1;
    }
    """

    MENU_TEXT = (
        "Commands:\n"
        "  :help\n"
        "  :login\n"
        "  :dashboard\n"
        "  :accounts\n"
        "  :opportunities\n"
        "  :search <q>\n"
        "  :account <id>\n"
        "  :opp <id>\n"
        "  :activities <id>\n"
        "  :contacts\n"
        "  :contact <q>\n"
        "\n"
        "Natural language:\n"
        "  Just type a question like:\n"
        "    'What is my pipeline value?'\n"
        "    'Show me deals in proposal stage'\n"
        "    'What are the recent activities?'"
    )

    def compose(self):
        yield Header()

        with Container(id="outer"):
            with Container(id="left"):
                yield Static(self.MENU_TEXT, id="menu")
                yield Input(placeholder="Type a command or question...", id="input")

            with Container(id="right"):
                yield Log(id="output")

        yield Footer()

    def on_mount(self):
        self._log("pipeline-tui v0.1.0")
        self._log("Use the left panel for commands.")
        self._log("Results appear in the right panel.")
        self._log("---")
        self._login_waiting_for_email = False
        self._login_email = None
        self._input = self.query_one("#input", Input)

    def _log(self, text: str):
        self.query_one("#output", Log).write_line(text)

    def _clear_input(self):
        self._input.value = ""

    def _mask_password(self, query: str) -> str:
        return "*" * len(query)

    def _format_account(self, acc):
        lines = []
        lines.append(f"  ID:       {acc.get('id', '-')}")
        lines.append(f"  Name:     {acc.get('name', '-')}")
        lines.append(f"  Industry: {acc.get('industry', '-')}")
        lines.append(f"  Phone:    {acc.get('phone', '-')}")
        lines.append(f"  Email:    {acc.get('email', acc.get('company_email', '-'))}")
        lines.append(f"  Website:  {acc.get('website', '-')}")
        lines.append(f"  Status:   {acc.get('status', '-')}")
        return "\n".join(lines)

    def _format_opportunity(self, opp):
        lines = []
        lines.append(f"  ID:           {opp.get('id', '-')}")
        lines.append(f"  Name:         {opp.get('name', opp.get('opportunity_name', '-'))}")
        lines.append(f"  Stage:        {opp.get('stage', '-')}")
        lines.append(f"  Value:        {opp.get('totalValue', opp.get('total_value', opp.get('value', opp.get('amount', '-'))))}")
        lines.append(f"  Account:      {opp.get('account_name', opp.get('account_id', '-'))}")
        lines.append(f"  Close Date:   {opp.get('close_date', '-')}")
        lines.append(f"  Probability:  {opp.get('probability', '-')}")
        return "\n".join(lines)

    def _format_contact(self, contact):
        name = contact.get('first_name', '') + ' ' + contact.get('last_name', '')
        name = name.strip() or contact.get('name', '-')
        phone = contact.get('mobile_phone', contact.get('business_phone', contact.get('phone', '-')))
        title = contact.get('job_title', contact.get('title', '-'))
        lines = []
        lines.append(f"  ID:         {contact.get('id', '-')}")
        lines.append(f"  Name:       {name}")
        lines.append(f"  Email:      {contact.get('email', '-')}")
        lines.append(f"  Phone:      {phone}")
        lines.append(f"  Title:      {title}")
        lines.append(f"  Account:    {contact.get('account_name', contact.get('account_id', '-'))}")
        return "\n".join(lines)

    def _format_activity(self, act):
        lines = []
        lines.append(f"  ID:         {act.get('id', '-')}")
        lines.append(f"  Type:       {act.get('type', '-')}")
        lines.append(f"  Subject:    {act.get('subject', '-')}")
        lines.append(f"  Date:       {act.get('date', act.get('created_at', '-'))}")
        lines.append(f"  Opp:        {act.get('_opp', act.get('opportunity_name', '-'))}")
        return "\n".join(lines)

    def _format_single_record(self, data, fmt_func):
        return fmt_func(data)

    def _format_list(self, items, fmt_func, title):
        lines = [f"--- {title} ({len(items)} total) ---"]
        for i, item in enumerate(items):
            lines.append(f"\n[{i+1}]")
            lines.append(fmt_func(item))
        lines.append("")
        return "\n".join(lines)

    def _format_dashboard(self, stats):
        lines = []
        lines.append("--- Dashboard ---")
        lines.append(f"  Total Opportunities: {stats.get('total_opportunities', 0)}")
        lines.append(f"  Total Pipeline Value: ${stats.get('total_pipeline_value', 0):,.2f}")
        lines.append(f"  Total Accounts: {stats.get('total_accounts', 0)}")
        lines.append("")
        lines.append("  Deals by Stage:")
        for stage, count in stats.get("deals_by_stage", {}).items():
            lines.append(f"    {stage}: {count}")
        lines.append("")
        recent = stats.get("recent_activities", [])
        if recent:
            lines.append("  Recent Activities:")
            for act in recent[:5]:
                lines.append(f"    [{act.get('type', '?')}] {act.get('subject', act.get('description', '-'))} - {act.get('_opp', '-')}")
        else:
            lines.append("  No recent activities")
        lines.append("")
        return "\n".join(lines)

    def _display_result(self, tool_name, result):
        import json
        try:
            data = json.loads(result)
        except json.JSONDecodeError:
            self._log(result)
            return

        if tool_name == "get_dashboard_stats":
            self._log(self._format_dashboard(data))
        elif tool_name == "list_accounts":
            if isinstance(data, list):
                self._log(self._format_list(data, self._format_account, "Accounts"))
            else:
                self._log(self._format_single_record(data, self._format_account))
        elif tool_name == "search_accounts":
            if isinstance(data, list):
                self._log(self._format_list(data, self._format_account, "Search Results"))
            else:
                self._log(self._format_single_record(data, self._format_account))
        elif tool_name == "get_account":
            if isinstance(data, dict):
                self._log(self._format_single_record(data, self._format_account))
            else:
                self._log(result)
        elif tool_name == "list_opportunities":
            if isinstance(data, list):
                self._log(self._format_list(data, self._format_opportunity, "Opportunities"))
            else:
                self._log(self._format_single_record(data, self._format_opportunity))
        elif tool_name == "get_opportunity":
            if isinstance(data, dict):
                self._log(self._format_single_record(data, self._format_opportunity))
            else:
                self._log(result)
        elif tool_name == "list_contacts":
            if isinstance(data, list):
                self._log(self._format_list(data, self._format_contact, "Contacts"))
            else:
                self._log(self._format_single_record(data, self._format_contact))
        elif tool_name == "list_all_contacts":
            if isinstance(data, list):
                self._log(self._format_list(data, self._format_contact, "All Contacts"))
            else:
                self._log(self._format_single_record(data, self._format_contact))
        elif tool_name == "search_contacts":
            if isinstance(data, list):
                self._log(self._format_list(data, self._format_contact, "Contact Search Results"))
            else:
                self._log(self._format_single_record(data, self._format_contact))
        elif tool_name == "get_activities":
            if isinstance(data, list):
                self._log(self._format_list(data, self._format_activity, "Activities"))
            else:
                self._log(self._format_single_record(data, self._format_activity))
        else:
            self._log(result)

    def on_input_submitted(self, event):
        query = event.value.strip()
        if not query:
            self._clear_input()
            return

        if self._login_waiting_for_email is False and self._login_email is not None:
            self._log(f"> {self._login_email}")
            self._log(f"> {self._mask_password(query)}")

            if query == ":cancel":
                self._log("Login cancelled.")
                self._login_email = None
                self._log("---")
                self._clear_input()
                return
            from api.client import api
            try:
                api.sync_login(self._login_email, query)
                self._log("Authenticated successfully!")
                self._log(f"Token: {api.token[:12]}...")
                self._login_email = None
            except Exception as e:
                self._log(f"Login failed: {e}")
                self._login_email = None
            self._log("---")
            self._clear_input()
            return

        if self._login_waiting_for_email:
            self._log(f"> {query}")

            if query == ":cancel":
                self._log("Login cancelled.")
                self._login_waiting_for_email = False
                self._log("---")
                self._clear_input()
                return
            self._login_email = query
            self._login_waiting_for_email = False
            self._log("[Enter your password]")
            self._clear_input()
            return

        self._log(f"> {query}")

        if query == ":help":
            self._log("Commands:")
            self._log("  :help          - Show this help")
            self._log("  :login         - Authenticate with the CRM")
            self._log("  :dashboard     - Show pipeline summary")
            self._log("  :accounts      - List all accounts")
            self._log("  :opportunities - List all opportunities")
            self._log("  :contacts      - List all contacts")
            self._log("  :contact <q>   - Search contacts")
            self._log("")
            self._log("Natural language questions:")
            self._log("  Just type a question like:")
            self._log("    'What is my pipeline value?'")
            self._log("    'Show me deals in proposal stage'")
            self._log("    'What are the recent activities?'")
            self._log("---")

        elif query == ":login":
            self._login_waiting_for_email = True
            self._log("[Enter your email address]")

        elif query == ":dashboard":
            self._run_tool("get_dashboard_stats", {})

        elif query == ":accounts":
            self._run_tool("list_accounts", {"limit": 50})

        elif query == ":opportunities":
            self._run_tool("list_opportunities", {})

        elif query.startswith(":search "):
            q = query[8:]
            self._run_tool("search_accounts", {"query": q})

        elif query.startswith(":account "):
            aid = query[9:]
            self._run_tool("get_account", {"account_id": aid})

        elif query.startswith(":opp "):
            oid = query[5:]
            self._run_tool("get_opportunity", {"opportunity_id": oid})

        elif query.startswith(":activities "):
            oid = query[10:]
            self._run_tool("get_activities", {"opportunity_id": oid})

        elif query == ":contacts":
            self._run_tool("list_all_contacts", {"limit": 100})

        elif query.startswith(":contact "):
            q = query[9:]
            self._run_tool("search_contacts", {"query": q})

        else:
            self._run_qa(query)

        self._clear_input()

    def _run_tool(self, tool_name, args):
        from tools import TOOLS
        tool_map = {t.name: t for t in TOOLS}
        tool = tool_map.get(tool_name)
        if not tool:
            self._log(f"Unknown tool: {tool_name}")
            return

        self._log(f"[Calling {tool_name}({args})...]")
        try:
            result = tool.invoke(args)
            self._display_result(tool_name, result)
        except Exception as e:
            self._log(f"Error: {e}")
        self._log("---")

    def _run_qa(self, question):
        self._log("[Asking AI...]")
        try:
            answer = ask(question)
            width = self.size.width - 12
            for line in answer.splitlines():
                if len(line) > width:
                    for wrapped in textwrap.wrap(line, width=width):
                        self._log(wrapped)
                else:
                    self._log(line)
        except Exception as e:
            self._log(f"Error: {e}")
            self._log("Make sure the LLM endpoint is running at the URL in .env")
        self._log("---")


def main():
    app = PipelineApp()
    app.run()


if __name__ == "__main__":
    main()