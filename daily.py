from db import session_scope
from models import *
from fetcher import get_all_tracked_packages_from_community


if __name__ == "__main__":
    with session_scope() as session:
        communities = session.query(TrackedCommunity).all()
            
        for i in communities:
            packages = [p.full_name for p in i.packages]
            
            new_metrics = get_all_tracked_packages_from_community(i.slug, packages, session)
            
            session.add_all(new_metrics)
            
            session.flush()
    
    
    
