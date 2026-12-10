# 0001. Read-only API

The scraper (`openhansard/hansard-scraper`) owns the Postgres schema and every migration. The API has no Alembic, connects through a Postgres role that can only `SELECT`, and declares its own SQLModel class for each table it reads, with only the columns it uses.

Two alternatives were rejected. Letting both repos own parts of the schema would fork Alembic histories, so a column rename in one repo could break the other without warning. Importing the scraper's SQLModel classes into the API as a package would keep one set of models, but it would tie the API's release cycle and Python version to the scraper.

A scraper schema change that breaks a read shows up as a failing API query, and nobody has to notice a migration that landed in another repo. If the API ever needs to write, for example for user accounts or saved searches, those tables go in a separate schema that the API owns, and that change needs a new ADR.
