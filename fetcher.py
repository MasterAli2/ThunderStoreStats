from models import *
import ThunderstorePy
from sqlalchemy.orm import Session
import requests

def get_all_tracked_packages_from_community(community: str, tracked_packages: list[str], session: Session):
    tracked_set = set(tracked_packages)
    new_metrics = []
    
    packages = ThunderstorePy.getPackageList(community)
    sorted_packages = sorted(packages, key=lambda x: x.getTotalDownloads(), reverse=True)
    
    for index, package in enumerate(sorted_packages, start=1):
        if package.full_name not in tracked_set:
            continue
            
        tracked_set.discard(package.full_name)
        tracked_package = session.query(TrackedPackage).filter_by(full_name=package.full_name).first()
        
        if not tracked_package:
            continue
        
        new_metric = DailyMetric(
            download_count=package.getTotalDownloads(),
            rating_count=package.rating_score,
            version=package.versions[0].version_number if package.versions else None,
            download_leaderboard_place=index,
            package=tracked_package
        )
        
        new_metrics.append(new_metric)
    
    return new_metrics

def packageExists(full_name: str):
    try:
        ThunderstorePy.getPackageMetrics(full_name.split('-')[0], full_name.split('-')[1])
    except requests.exceptions.HTTPError as e:
        return False
    
    return True

