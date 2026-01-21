from db.database import engine
from db.models import Article

Article.metadata.create_all(bind=engine)
print("✅ TABLE CREATED SUCCESSFULLY")
