# Proposed Update: Dev Plane Enhancement and Plan Refinement

**Document Type**: Change Proposal  
**Date**: 2026-02-17  
**Status**: DRAFT — For Review  
**Based On**: Document alignment review and user feedback

---

## Executive Summary

This proposal captures the agreed-upon changes from the document alignment review session. The changes fall into three categories:

1. **Already Completed** — Document alignment phases 1-6
2. **New Features** — Budget Controller and Cost Tracker for Dev Plane
3. **Process Improvements** — Chapter dry-run validation

**Key Principles**:
- [`MASTER-PLAN-FINAL.md`](../../../MASTER-PLAN-FINAL.md) is the SSOT for the entire plan
- [`BUDGET.md`](../../../BUDGET.md) is the exclusive source for all budget/cost numbers

---

## Part 1: Completed Changes (Phases 1-6)

These changes have already been implemented and documented in [`CHANGE-LOG.md`](../../../CHANGE-LOG.md).

| Phase | Description | Status |
|-------|-------------|--------|
| Phase 1 | Remove broken references from MASTER-PLAN-FINAL.md | ✅ COMPLETE |
| Phase 2 | Standardize environment variable naming | ✅ COMPLETE |
| Phase 3 | Enforce BUDGET.md as single source of truth | ✅ COMPLETE |
| Phase 4 | Fix chapter dependency verification blocks | ✅ COMPLETE |
| Phase 5 | Align agent and human instructions | ✅ COMPLETE |
| Phase 6 | Final cleanups (STATE.md, README.md) | ✅ COMPLETE |

---

## Part 2: Implementation Order

**CRITICAL**: MASTER-PLAN-FINAL.md must be updated FIRST as it is the SSOT for the entire plan.

```mermaid
graph LR
    A[Completed: Phases 1-6] --> B[Update MASTER-PLAN-FINAL.md FIRST]
    B --> C[Create budget.py]
    C --> D[Create budget.html]
    D --> E[Update 001-initdb.sql]
    E --> F[Integrate into main.py]
    F --> G[Add Dry-Run to CH-01]
    G --> H[Update AGENT-PROMPT.md]
    H --> I[Add Dry-Run to remaining chapters]
```

---

## Part 3: Changes to MASTER-PLAN-FINAL.md

**Purpose**: Update the SSOT to reflect new scope before implementing features.

### 3.1 Move Hetzner to Phase 3

**Current**: Hetzner multi-cloud is sub-phase 1b.5  
**Change**: Move to Phase 3 as "3e: Multi-Cloud (Hetzner)"

### 3.2 Add Budget Controller to Phase 1b

**Add new sub-phase**: "1b.6 Budget Controller"

**Deliverables**:
- `devplane/app/budget.py` — Budget controller logic
- `devplane/app/templates/budget.html` — Budget dashboard widget
- Database table for spend tracking
- Integration with OpenRouter API calls

### 3.3 Add Dry-Run Validation to Phase 1b

**Add new sub-phase**: "1b.7 Dry-Run Validation"

**Deliverables**:
- Dry-Run section template for all chapters
- Updated AGENT-PROMPT.md with dry-run workflow

### 3.4 Update Critical Path

**New sequence**: 1b.1 → 1b.2 → 1b.3 → 1b.4 → 1b.6 → 1b.7 → Gate Check

---

## Part 4: New Features to Implement

### 4.1 Budget Controller for Dev Plane

**Purpose**: Programmatically enforce budget caps before AI API calls are made.

**Budget Caps**: See [`BUDGET.md`](../../../BUDGET.md) for all budget limits and cost targets.

#### Files to Create

| File | Purpose |
|------|---------|
| `devplane/app/budget.py` | Budget controller logic |
| `devplane/app/templates/budget.html` | Dashboard budget widget |

#### Files to Modify

| File | Changes |
|------|---------|
| `devplane/app/main.py` | Import budget controller, add routes |
| `devplane/init/001-initdb.sql` | Add `budget_spend` table |
| `BUDGET.md` | Add section on programmatic enforcement |

#### Database Schema

```sql
-- Add to 001-initdb.sql
CREATE TABLE budget_spend (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    amount DECIMAL(10, 4) NOT NULL,
    model VARCHAR(100),
    purpose TEXT,
    session_id VARCHAR(100),
    approved BOOLEAN DEFAULT true
);

CREATE INDEX idx_budget_timestamp ON budget_spend(timestamp);
CREATE INDEX idx_budget_session ON budget_spend(session_id);
```

#### Budget Controller Logic

```python
# devplane/app/budget.py
# Budget caps are read from BUDGET.md - this module enforces them

class BudgetController:
    """
    Enforces budget caps from BUDGET.md before API calls.
    All budget limits are defined in BUDGET.md - this module
    reads from that SSOT and enforces the caps.
    """
    
    # Caps are read from BUDGET.md, not hardcoded here
    # See BUDGET.md for actual values
    
    def check_before_call(self, estimated_cost: float, purpose: str) -> tuple[bool, str]:
        """
        Returns (allowed, reason) tuple.
        Blocks if call would exceed cap defined in BUDGET.md.
        """
        # Implementation reads caps from BUDGET.md
        pass
    
    def record_spend(self, amount: float, model: str, purpose: str, session_id: str):
        """
        Records spend to database for tracking.
        """
        pass
    
    def get_spend_summary(self, period: str) -> dict:
        """
        Returns spend summary for dashboard.
        period: 'today', 'week', 'month'
        """
        pass
```

#### Dashboard Widget

Add to Dev Plane dashboard showing:
- Daily spend vs cap (see BUDGET.md for cap values)
- Weekly spend vs cap
- Monthly spend vs cap
- Alert indicator at 80% of cap

---

### 4.2 Total Cost Tracker

**Purpose**: Track and display cumulative costs across all services.

**Integration Points**:

```
OpenRouter API calls → Budget Controller → Record to DB
                                          ↓
                              Dashboard Widget ← Cost Tracker
```

**Features**:
- Real-time cost accumulation
- Per-session cost tracking
- Per-model cost breakdown
- Historical cost charts (future)

**Cost Display**: All cost targets and caps are defined in [`BUDGET.md`](../../../BUDGET.md).

---

## Part 5: Process Improvements

### 5.1 Chapter Dry-Run Validation

**Purpose**: Verify chapter prerequisites before marking as READY.

**Documentation**: The dry-run process is defined in MASTER-PLAN-FINAL.md Phase 1b.7.

#### Files to Modify

| File | Changes |
|------|---------|
| `chapters/CH-01.md` | Add Dry-Run Validation section as template |
| `AGENT-PROMPT.md` | Add dry-run step to chapter execution workflow |
| `chapters/CH-02.md` through `CH-17.md` | Add Dry-Run Validation section |

#### Dry-Run Section Template

Add to each chapter after the Dependency Verification section:

```markdown
## Dry-Run Validation

Before marking this chapter as READY, verify all prerequisites:

### Environment Check
- [ ] All required environment variables exist in `.env.example`
- [ ] All required environment variables are set in actual `.env`

### File Check
- [ ] All referenced files exist in the project
- [ ] All referenced directories exist

### API Check
- [ ] All required API endpoints are reachable
- [ ] All required API tokens are valid

### Dependency Check
- [ ] All dependency chapters are marked ✅ COMPLETE
- [ ] No blockers exist in STATE.md

### Ready Confirmation
- [ ] All above checks passed
- [ ] Chapter marked as READY in INDEX.md
```

---

## Part 6: Files Changed Summary

### New Files

| File | Purpose |
|------|---------|
| `devplane/app/budget.py` | Budget controller logic |
| `devplane/app/templates/budget.html` | Budget dashboard widget |

### Modified Files

| File | Changes |
|------|---------|
| `MASTER-PLAN-FINAL.md` | Move Hetzner to Phase 3, add Budget Controller, add Dry-Run Validation |
| `devplane/app/main.py` | Import budget controller, add routes |
| `devplane/init/001-initdb.sql` | Add budget_spend table |
| `BUDGET.md` | Add programmatic enforcement section |
| `AGENT-PROMPT.md` | Add dry-run step to workflow |
| `chapters/CH-01.md` through `chapters/CH-17.md` | Add Dry-Run Validation section |

---

## Part 7: Success Criteria

### Budget Controller

- [ ] Budget controller blocks calls that would exceed caps defined in BUDGET.md
- [ ] Dashboard shows real-time spend vs caps from BUDGET.md
- [ ] Alert displays at 80% of any cap
- [ ] All spend recorded to database
- [ ] Per-session cost tracking works

### Dry-Run Validation

- [ ] CH-01 has Dry-Run section as template
- [ ] All chapters have Dry-Run section
- [ ] AGENT-PROMPT.md includes dry-run step
- [ ] Dry-run catches missing prerequisites

### Documentation

- [ ] MASTER-PLAN-FINAL.md reflects new critical path (SSOT)
- [ ] Hetzner moved to Phase 3 in MASTER-PLAN-FINAL.md
- [ ] Budget Controller documented in Phase 1b.6
- [ ] Dry-Run Validation documented in Phase 1b.7
- [ ] All cost numbers exclusively in BUDGET.md

---

## Part 8: Open Items Still TBD

| Item | Status | Decision Needed |
|------|--------|-----------------|
| Room Public IP Approach | TBD | Decide during 1b.3 implementation |
| Default Routing Profile | TBD | Experiment during Dev Plane usage |

---

## Approval

- [ ] Review completed
- [ ] Changes approved
- [ ] Ready to implement

**Approved by**: ________________  
**Date**: ________________

---

*Document created: 2026-02-17*  
*Based on: Document alignment review and user feedback session*
