from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class User(BaseModel):
    id: str
    email: str
    name: Optional[str] = None
    image: Optional[str] = None
    created_at: Optional[datetime] = None


class Account(BaseModel):
    id: str
    name: str
    website: Optional[str] = None
    industry: Optional[str] = None
    created_at: Optional[datetime] = None


class Contact(BaseModel):
    id: str
    account_id: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    job_title: Optional[str] = None
    email: Optional[str] = None
    mobile_phone: Optional[str] = None
    business_phone: Optional[str] = None
    created_at: Optional[datetime] = None


class Opportunity(BaseModel):
    id: str
    account_id: Optional[str] = None
    primary_contact_id: Optional[str] = None
    owner_user_id: str
    name: str
    stage: str = "qualification"
    total_value: Optional[float] = None
    expected_close_date: Optional[datetime] = None
    close_date: Optional[datetime] = None
    metadata: dict = Field(default_factory=dict)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class Activity(BaseModel):
    id: str
    opportunity_id: Optional[str] = None
    type: str = "note"
    description: Optional[str] = None
    status: str = "not_started"
    assigned_to: Optional[str] = None
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class DashboardStats(BaseModel):
    pipeline_value: float = 0.0
    opportunities_by_stage: dict[str, int] = Field(default_factory=dict)
    recent_activities: list[Activity] = Field(default_factory=list)
    total_accounts: int = 0
    total_opportunities: int = 0