# System Architecture & Design Documentation
## Transaction Problem Detection and Alert System
**5th-Semester Academic Mini Project (PDR Reference)**

---

## 1. High-Level Flow
```
User (Browser)
    │
    ▼
Flask Presentation Layer (HTML5 / Vanilla JS / CSS3)
    │
    ▼
Flask Application Controller (Routes & RBAC Middleware)
    │
    ▼
Transaction Processing & Problem Detection Service
    │
    ├─── [Successful] ───────────► Record Transaction ───► Display Success Receipt
    │
    └─── [Non-Successful] ───────► Auto-Generate Ticket (TKT)
                                         │
                                         ├──► Insert Status History ('New')
                                         ├──► Create User In-App Notification
                                         └──► Dispatch Structured Officer Email Alert (SMTP)
                                                    │
                                                    ▼
                                         Officer Investigation Console
                                         (New ➔ Under Investigation ➔ Resolved)
```

---

## 2. Database Entity-Relationship Model (PDR Section 11)

```mermaid
erDiagram
    USERS ||--o{ TRANSACTIONS : "submits"
    USERS ||--o{ TICKETS : "owns"
    USERS ||--o{ NOTIFICATIONS : "receives"
    TRANSACTIONS ||--o| TICKETS : "linked to"
    OFFICERS ||--o{ TICKETS : "investigates"
    TICKETS ||--o{ STATUS_HISTORY : "tracks"
    TICKETS ||--o{ NOTIFICATIONS : "triggers"

    USERS {
        VARCHAR user_id PK
        VARCHAR name
        VARCHAR email UK
        VARCHAR phone
        VARCHAR password_hash
        TIMESTAMP created_at
    }

    OFFICERS {
        VARCHAR officer_id PK
        VARCHAR name
        VARCHAR email UK
        VARCHAR institution
        VARCHAR password_hash
        TIMESTAMP created_at
    }

    TRANSACTIONS {
        VARCHAR transaction_id PK
        VARCHAR user_id FK
        NUMERIC amount
        VARCHAR institution
        TIMESTAMP date_time
        VARCHAR status
        VARCHAR error_type
        VARCHAR reference_code
    }

    TICKETS {
        VARCHAR ticket_id PK
        VARCHAR transaction_id FK
        VARCHAR user_id FK
        VARCHAR problem
        VARCHAR priority
        VARCHAR status
        VARCHAR officer_id FK
        TEXT remarks
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    NOTIFICATIONS {
        INTEGER notification_id PK
        VARCHAR user_id FK
        VARCHAR ticket_id FK
        TEXT message
        VARCHAR channel
        TIMESTAMP sent_at
        BOOLEAN read_status
    }

    STATUS_HISTORY {
        INTEGER history_id PK
        VARCHAR ticket_id FK
        VARCHAR old_status
        VARCHAR new_status
        VARCHAR changed_by
        TIMESTAMP changed_at
    }
```

---

## 3. End-to-End Workflow Stages (PDR Section 7)
1. **User Authentication**: Standard user logs into the web application.
2. **Transaction Simulation**: User enters Amount and Institution, selecting the outcome (`Successful`, `Pending`, `Failed`, `Network Error`, `Technical Error`, or `Incorrect Beneficiary`).
3. **Problem Classification**: If outcome is not `Successful`, backend classifies error type and priority.
4. **Automated Ticket Creation**: Unique sequential ID (e.g. `TKT1001`) generated and stored with status `New`.
5. **Officer Alert**: Structured email generated and dispatched to the configured officer email address.
6. **Officer Review**: Officer logs into the Officer Console, views pending complaints, and changes status to `Under Investigation` with investigation remarks.
7. **Resolution**: Officer finalizes review and marks ticket as `Resolved`.
8. **User Tracking & Notification**: User sees status timeline, officer notes, and receives an in-app resolution notification.
