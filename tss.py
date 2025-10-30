from flask import Flask, request, jsonify
import db
from models import *
from fetcher import packageExists, get_all_tracked_packages_from_community
from flask_cors import CORS
from datetime import date, timedelta
from random import randint
from sqlalchemy import and_, text

import config

app = Flask(__name__)
CORS(app, origins=config.cors_origins)

@app.route('/track/', methods=['POST'])
def track_submit1():
    with db.session_scope() as session:
        name = request.form.get("full_name")
        community = request.form.get("community")
        
        if not name:
            return jsonify({"message":"Package name is required", "success":False}), 400
        
        if len(name.split('-')) < 2:
            return jsonify({"message":"Invalid package name", "success":False}), 400
        
        if not packageExists(name):
            return jsonify({"message":"This package does not exist", "success":False}), 404
        
        if session.query(TrackedPackage).filter_by(full_name=name).count() != 0:
            return jsonify({"message":"This package is already tracked", "success":False}), 409
        
        if session.query(TrackedCommunity).filter_by(slug=community).count() == 0:
            return jsonify({"message":"The specified community is not supported", "success":False}), 404
        
        new_tracked_package = TrackedPackage(full_name=name, community=session.query(TrackedCommunity).filter_by(slug=community).first())
        session.add(new_tracked_package)
        
        return jsonify({"message":f"Successfully started tracking {name} in community {community}", "success":True}), 201

@app.route("/refresh_metrics/")
def refresh_metrics():
    return "nuh uh", 403
    
    with db.session_scope() as session:        
        tracked_communities = session.query(TrackedCommunity).all()
        
        for index, val in enumerate(tracked_communities):
            print(val.slug)
            packages = []
            for i in val.packages:
                packages.append(i.full_name)
            
            print(packages)
            
            new_metrics = get_all_tracked_packages_from_community(val.slug, packages, session)
            
            session.add_all(new_metrics)
            session.commit()
        
        return "yay", 200

@app.route("/get-metrics/", methods=['POST'])
def view_metric():
    with db.session_scope() as session:
        package = request.form.get("package")
        community = request.form.get("community")
        
        comm = session.query(TrackedCommunity).filter_by(slug=community).first()
        if not comm:
            return jsonify({"message":"Invalid community", "success": False}), 404

        if len(package.split('-')) < 2:
            return jsonify({"message":"Invalid package format", "success": False}), 400
        
        true_package = session.query(TrackedPackage).filter_by(full_name=package).first()
        if not true_package:
            return jsonify({"message":"Package not found", "success": False}), 404

        metrics = (
            session.query(DailyMetric)
            .filter(DailyMetric.package_id == true_package.id)
            .order_by(DailyMetric.timestamp)
            .all()
        )

        if not metrics:
            return jsonify({"message":"No Metric Data Found", "success": False}), 404 

        versions = {}
        for m in metrics:
            if m.version not in versions:
                if m.version is None:
                    continue
                
                a = {"type":'line', "xMin":m.timestamp.isoformat(), "xMax":m.timestamp.isoformat(), "borderColor":'rgb(136, 136, 136)', "borderWidth": 1}
                versions[m.version] = a
        
        raw_data1 = DailyMetric.metrics_to_dict(metrics)
        raw_data1[-1]["local_metrics_count"] = len(metrics)
        raw_data1[-1]["global_packages_count"] = session.query(TrackedPackage).count()
        raw_data1[-1]["global_metrics_count"] = session.query(DailyMetric).count()

        db_name = session.bind.url.database
        size_mb = session.execute(
            text(
                "SELECT SUM(data_length + index_length)/1024/1024 AS size_mb "
                "FROM information_schema.tables "
                "WHERE table_schema = :db_name"
            ),
            {"db_name": db_name}
        ).scalar()


        raw_data1[-1]["global_db_size"] = f"{size_mb:.2f}"




        return jsonify({"message":"Retrieved data successfully", "success":True, "data":raw_data1, "anotations":versions})

def generate_test_metrics_for_all_packages(session, days: int = 10, start_date: date = date.today()):
    all_metrics = []
    tracked_packages = session.query(TrackedPackage).all()
    if not tracked_packages:
        return all_metrics
    
    package_counters = {
        pkg.full_name: {"downloads": randint(50, 100), "ratings": randint(5, 20)}
        for pkg in tracked_packages
    }
    
    for day_offset in range(days):
        current_date = start_date + timedelta(days=day_offset)
        
        for index, pkg in enumerate(tracked_packages, start=1):
            existing_metric = session.query(DailyMetric).filter(
                and_(
                    DailyMetric.package_id == pkg.id,
                    DailyMetric.timestamp == current_date
                )
            ).first()
            
            if existing_metric:
                continue
            
            place = randint(1, 100)
            package_counters[pkg.full_name]["downloads"] += randint(10, 1000)
            package_counters[pkg.full_name]["ratings"] += randint(10, 100)
            
            metric = DailyMetric(
                download_count=package_counters[pkg.full_name]["downloads"],
                rating_count=package_counters[pkg.full_name]["ratings"],
                version=f"1.{day_offset}",
                download_leaderboard_place=place,
                package=pkg,
                timestamp=current_date
            )
            all_metrics.append(metric)
    
    return all_metrics


