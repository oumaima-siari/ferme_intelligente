
import cv2

ZONE = (100,100,540,380)

def draw_zone(frame):

    x1,y1,x2,y2 = ZONE

    cv2.rectangle(frame,(x1,y1),(x2,y2),(255,0,0),2)

    cv2.putText(frame,"Zone surveillance",
                (x1,y1-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255,0,0),
                2)

    return frame


def is_in_zone(x,y):

    x1,y1,x2,y2 = ZONE

    if x1 < x < x2 and y1 < y < y2:
        return True
    else:
        return False 