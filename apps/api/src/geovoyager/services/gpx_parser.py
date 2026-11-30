import gpxpy
from dataclasses import dataclass, field
from typing import List, Dict, Any
from datetime import datetime


@dataclass
class TrackStats:
    distance: float
    duration: int  # 秒
    elevation_gain: float
    point_count: int
    points: List[Dict[str, Any]] = field(default_factory=list)


def parse_gpx_content(content: bytes) -> TrackStats:
    gpx = gpxpy.parse(content.decode('utf-8') if isinstance(content, bytes) else content)

    total_distance = 0.0
    total_elevation_gain = 0.0
    points = []
    first_time = None
    last_time = None

    # 1. 提取所有轨迹点，并记录首尾时间
    for track in gpx.tracks:
        for segment in track.segments:
            for point in segment.points:
                point_data = {
                    "lat": point.latitude,
                    "lon": point.longitude,
                    "ele": point.elevation if point.elevation else 0.0,
                    "time": point.time.isoformat() if point.time else None
                }
                points.append(point_data)

                # 记录时间
                if point.time:
                    if first_time is None:
                        first_time = point.time
                    last_time = point.time

    # 2. 计算统计数据
    for track in gpx.tracks:
        total_distance += track.length_3d()
        extremes = track.get_elevation_extremes()
        if extremes.maximum and extremes.minimum:
            total_elevation_gain += (extremes.maximum - extremes.minimum)

    # 3. 计算时长（秒）
    duration = 0
    if first_time and last_time:
        # 确保 last_time 在 first_time 之后（防止 GPX 文件时间乱序）
        if last_time > first_time:
            duration = int((last_time - first_time).total_seconds())

    return TrackStats(
        distance=round(total_distance, 2),
        duration=duration,  # <--- 这里不再是 0 了
        elevation_gain=round(total_elevation_gain, 2),
        point_count=len(points),
        points=points
    )