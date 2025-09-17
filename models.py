from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func

Base = declarative_base()

class TrackedPackage(Base):
    __tablename__ = "tracked_package"
    
    id = Column(Integer, primary_key=True)
    full_name = Column(String(64), unique=True, index=True)
    
    community_id = Column(Integer, ForeignKey("tracked_community.id", ondelete="CASCADE"), nullable=False, index=True)
    
    community = relationship("TrackedCommunity", backref="packages")

    

class DailyMetric(Base):
    __tablename__ = "daily_metric"

    id = Column(Integer, primary_key=True)
    package_id = Column(Integer, ForeignKey("tracked_package.id", ondelete="CASCADE"), nullable=False, index=True)
    
    download_count = Column(Integer, nullable=False)
    rating_count = Column(Integer, nullable=False)
    
    version = Column(String(64), nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)

    download_leaderboard_place = Column(Integer)

    package = relationship("TrackedPackage", backref="daily_metrics")
    
    @staticmethod
    def metrics_to_dict(metrics: 'DailyMetric'):
        return [
            {
                "time": m.timestamp.isoformat(),
                "Downloads": m.download_count,
                "Rating": m.rating_count,
                "Place": m.download_leaderboard_place
            }
            for m in metrics
        ]

    
class TrackedCommunity(Base):
    __tablename__ = "tracked_community"
    
    id = Column(Integer, primary_key=True)
    slug = Column(String(32), nullable=False, unique=True, index=True)

