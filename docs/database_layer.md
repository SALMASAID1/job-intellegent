# Database Layer (`database/`)

The platform relies on a sophisticated relational schema utilizing **PostgreSQL** driven completely by advanced **SQLAlchemy ORM** implementation strategies.

## Core Responsibilities
- Decouple the physical Database engine parameters from the Logic parameters natively via Repository structural patterns.
- Securely store and version hashed passwords natively relying on `passlib(bcrypt)`.
- Establish Foreign Relationship parameters between isolated entities (A `User` manages `Applications`, `Companies` output `JobOffers`).

---

## Directory Structure & Component Mapping

### 1. `/models`
The active SQLAlchemy mapped table definitions representing physical DB state natively.
- `base.py`: The declarative parent class including standardized `created_at` timestamp mixins inherited universally.
- `job_offer.py`: A massively critical node housing specific constraints like Hash URL unique constraints `job_id` and raw PostgreSQL **GIN Indexed Arrays** for skills to guarantee extreme search speed efficiency.
- `user.py`: Standard Identity definition mapping back to `Profile`, `Timeline`, and `Application` schemas.

### 2. `/repositories`
State modification abstraction classes defining exact repeatable DB transactions.
- Provides functions like `job_repo.get_by_id(...)` enforcing atomic `Session.commit()` strategies wrapped logically preventing arbitrary DB lockouts.

### 3. `connection.py`
Engine generator utilizing standard `.env` `DATABASE_URL` routing protocols safely executing logical connection pool setups against standard local or cloud PostgreSQL boundaries.
