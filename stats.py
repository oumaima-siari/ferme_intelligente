
from zone_manager import is_in_zone

def update_stats(detections):

    stats_zone = {}
    stats_hors = {}

    for det in detections:

        x1,y1,x2,y2,label = det

        cx = (x1 + x2) // 2
        cy = (y1 + y2) // 2

        if is_in_zone(cx,cy):

            stats_zone[label] = stats_zone.get(label,0) + 1

        else:

            stats_hors[label] = stats_hors.get(label,0) + 1

    return stats_zone, stats_hors


def count_total(detections):

    stats_total = {}

    for det in detections:

        label = det[4]

        stats_total[label] = stats_total.get(label,0) + 1

    return stats_total
