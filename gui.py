import sys
import cv2
import datetime
import winsound

from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QPushButton,
    QFileDialog,
    QSizePolicy
)

from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap

from detector import detect_animals
from zone_manager import draw_zone, is_in_zone
from stats import update_stats, count_total


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Ferme Intelligente - Tableau de Bord")
        self.setGeometry(100, 100, 1300, 750)

        # ================= CSS =================
        try:
            with open("ui/style.css", "r") as f:
                self.setStyleSheet(f.read())

        except Exception as e:
            print("Erreur CSS :", e)

        # ================= CENTRAL =================
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(10, 10, 10, 10)
        self.main_layout.setSpacing(10)

        # =====================================================
        # LEFT PANEL
        # =====================================================
        self.left_panel = QWidget()
        self.left_layout = QVBoxLayout(self.left_panel)

        self.main_layout.addWidget(self.left_panel, 4)

        self.title_label = QLabel("Surveillance de la Ferme")
        self.title_label.setObjectName("title")

        self.left_layout.addWidget(self.title_label)

        self.clock_label = QLabel("Mode : Aucun")
        self.clock_label.setObjectName("clock")

        self.left_layout.addWidget(self.clock_label)

        self.alert_label = QLabel("ALERTE : ANIMAL HORS ZONE !")
        self.alert_label.setObjectName("alert_label")
        self.alert_label.setAlignment(Qt.AlignCenter)
        self.alert_label.setVisible(False)

        self.left_layout.addWidget(self.alert_label)

        # ================= VIDEO FEED =================
        self.video_feed = QLabel()

        self.video_feed.setObjectName("video_feed")

        self.video_feed.setAlignment(Qt.AlignCenter)

        self.video_feed.setMinimumSize(850, 600)

        self.video_feed.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding
        )

        self.video_feed.setText("Aucune source sélectionnée")

        self.left_layout.addWidget(self.video_feed)

        # =====================================================
        # RIGHT PANEL
        # =====================================================
        self.right_panel = QFrame()

        self.right_panel.setObjectName("side_panel")

        self.right_panel.setFixedWidth(320)

        self.right_layout = QVBoxLayout(self.right_panel)

        self.main_layout.addWidget(self.right_panel)

        # ================= OPTIONS =================
        self.options_title = QLabel("Options d'analyse")
        self.options_title.setObjectName("title")

        self.right_layout.addWidget(self.options_title)

        self.btn_load_image = QPushButton("Charger une image")
        self.btn_load_image.clicked.connect(self.load_image_mode)

        self.right_layout.addWidget(self.btn_load_image)

        self.btn_load_video = QPushButton("Charger une vidéo")
        self.btn_load_video.clicked.connect(self.load_video_mode)

        self.right_layout.addWidget(self.btn_load_video)

        self.btn_start_webcam = QPushButton("Démarrer Webcam")
        self.btn_start_webcam.clicked.connect(self.start_webcam_mode)

        self.right_layout.addWidget(self.btn_start_webcam)

        # =====================================================
        # VIDEO CONTROLS
        # =====================================================
        self.video_controls = QFrame()

        self.video_controls.setVisible(False)

        self.video_controls_layout = QVBoxLayout(
            self.video_controls
        )

        self.time_label = QLabel("00:00 / 00:00")
        self.time_label.setObjectName("clock")
        self.time_label.setAlignment(Qt.AlignCenter)

        self.video_controls_layout.addWidget(self.time_label)

        self.buttons_layout = QHBoxLayout()

        self.btn_play = QPushButton("Play")
        self.btn_play.clicked.connect(self.play_video)

        self.btn_pause = QPushButton("Pause")
        self.btn_pause.clicked.connect(self.pause_video)

        self.btn_stop = QPushButton("Stop")
        self.btn_stop.clicked.connect(self.stop_video)

        self.buttons_layout.addWidget(self.btn_play)
        self.buttons_layout.addWidget(self.btn_pause)
        self.buttons_layout.addWidget(self.btn_stop)

        self.video_controls_layout.addLayout(
            self.buttons_layout
        )

        self.right_layout.addWidget(self.video_controls)

        # =====================================================
        # STATS
        # =====================================================
        self.stats_title = QLabel("Statistiques")
        self.stats_title.setObjectName("title")

        self.right_layout.addWidget(self.stats_title)

        self.in_zone_title = QLabel("Animaux dans la zone")
        self.in_zone_title.setObjectName("subtitle_green")

        self.right_layout.addWidget(self.in_zone_title)

        self.in_zone_labels = QLabel("Aucun")
        self.in_zone_labels.setObjectName("stat_label")

        self.right_layout.addWidget(self.in_zone_labels)

        self.out_zone_title = QLabel("Animaux hors zone")
        self.out_zone_title.setObjectName("subtitle")

        self.right_layout.addWidget(self.out_zone_title)

        self.out_zone_labels = QLabel("Aucun")
        self.out_zone_labels.setObjectName("stat_label")

        self.right_layout.addWidget(self.out_zone_labels)

        self.total_title = QLabel("Total par espèce")
        self.total_title.setObjectName("subtitle_yellow")

        self.right_layout.addWidget(self.total_title)

        self.total_labels = QLabel("Aucun")
        self.total_labels.setObjectName("stat_label")

        self.right_layout.addWidget(self.total_labels)

        self.right_layout.addStretch()

        # =====================================================
        # VIDEO VARIABLES
        # =====================================================
        self.cap = None

        self.timer = QTimer(self)

        self.timer.timeout.connect(
            self.update_video_frame
        )

        self.current_mode = None

        self.video_paused = False

        self.video_total_ms = 0

    # =====================================================
    # CLEANUP
    # =====================================================
    def cleanup_current_mode(self):

        if self.timer.isActive():
            self.timer.stop()

        if self.cap is not None:
            self.cap.release()
            self.cap = None

        self.video_controls.setVisible(False)

        self.btn_start_webcam.setEnabled(True)

        self.btn_start_webcam.setText(
            "Démarrer Webcam"
        )

        self.alert_label.setVisible(False)

    # =====================================================
    # IMAGE MODE
    # =====================================================
    def load_image_mode(self):

        self.cleanup_current_mode()

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Choisir image",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp)"
        )

        if file_path:

            self.current_mode = "image"

            self.clock_label.setText(
                "Mode : Image"
            )

            frame = cv2.imread(file_path)

            if frame is not None:

                self.process_and_display_frame(
                    frame,
                    is_video=False
                )

    # =====================================================
    # VIDEO MODE
    # =====================================================
    def load_video_mode(self):

        self.cleanup_current_mode()

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Choisir vidéo",
            "",
            "Vidéos (*.mp4 *.avi *.mov *.mkv)"
        )

        if file_path:

            self.cap = cv2.VideoCapture(file_path)

            if not self.cap.isOpened():

                self.video_feed.setText(
                    "Impossible d'ouvrir vidéo"
                )

                return

            self.current_mode = "video"

            self.video_controls.setVisible(True)

            self.video_paused = False

            frames = self.cap.get(
                cv2.CAP_PROP_FRAME_COUNT
            )

            fps = self.cap.get(
                cv2.CAP_PROP_FPS
            )

            if fps > 0:

                self.video_total_ms = (
                    frames / fps
                ) * 1000

            self.clock_label.setText(
                "Mode : Vidéo"
            )

            self.timer.start(30)

    # =====================================================
    # WEBCAM MODE
    # =====================================================
    def start_webcam_mode(self):

        self.cleanup_current_mode()

        self.cap = cv2.VideoCapture(0)

        if not self.cap.isOpened():

            self.video_feed.setText(
                "Impossible d'ouvrir webcam"
            )

            return

        self.current_mode = "webcam"

        self.btn_start_webcam.setEnabled(False)

        self.btn_start_webcam.setText(
            "Webcam Active"
        )

        self.timer.start(30)

    # =====================================================
    # PLAY
    # =====================================================
    def play_video(self):

        if self.current_mode == "video":

            self.video_paused = False

    # =====================================================
    # PAUSE
    # =====================================================
    def pause_video(self):

        if self.current_mode == "video":

            self.video_paused = True

    # =====================================================
    # STOP
    # =====================================================
    def stop_video(self):

        self.cleanup_current_mode()

        self.current_mode = None

        self.clock_label.setText(
            "Mode : Aucun"
        )

        self.update_stats_ui({}, {}, {})

        self.video_feed.clear()

    # =====================================================
    # UPDATE VIDEO
    # =====================================================
    def update_video_frame(self):

        if self.cap is None:
            return

        if (
            self.current_mode == "video"
            and self.video_paused
        ):
            return

        ret, frame = self.cap.read()

        if not ret:

            if self.current_mode == "video":
                self.stop_video()

            return

        if self.current_mode == "webcam":
            frame = cv2.flip(frame, 1)

        self.process_and_display_frame(
            frame,
            is_video=True
        )

    # =====================================================
    # FORMAT TIME
    # =====================================================
    def format_time(self, ms):

        seconds = int(ms / 1000)

        minutes = seconds // 60

        seconds = seconds % 60

        return f"{minutes:02d}:{seconds:02d}"

    # =====================================================
    # PROCESS FRAME
    # =====================================================
    def process_and_display_frame(
        self,
        frame,
        is_video=True
    ):

        # ================= FIX ZOOM =================
        frame_height, frame_width = frame.shape[:2]

        max_width = 1000
        max_height = 650

        scale = min(
            max_width / frame_width,
            max_height / frame_height
        )

        new_width = int(frame_width * scale)
        new_height = int(frame_height * scale)

        frame = cv2.resize(
            frame,
            (new_width, new_height)
        )

        # ================= CLOCK =================
        if self.current_mode == "webcam":

            current_time = datetime.datetime.now(
            ).strftime("%H:%M:%S")

            self.clock_label.setText(
                f"Mode : Webcam | {current_time}"
            )

        elif self.current_mode == "video":

            current_ms = self.cap.get(
                cv2.CAP_PROP_POS_MSEC
            )

            self.time_label.setText(
                f"{self.format_time(current_ms)} / "
                f"{self.format_time(self.video_total_ms)}"
            )

        # ================= DETECTION =================
        detections = detect_animals(frame)

        # ================= ZONE =================
        frame = draw_zone(frame)

        # ================= DRAW =================
        for x1, y1, x2, y2, label in detections:

            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2

            if is_in_zone(cx, cy):
                color = (0, 255, 0)
            else:
                color = (0, 0, 255)

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                color,
                2
            )

            cv2.putText(
                frame,
                label,
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )

            cv2.circle(
                frame,
                (cx, cy),
                5,
                (255, 255, 255),
                -1
            )

        # ================= STATS =================
        stats_zone, stats_hors = update_stats(
            detections
        )

        stats_total = count_total(
            detections
        )

        self.update_stats_ui(
            stats_zone,
            stats_hors,
            stats_total
        )

        # ================= ALERT =================
        if len(stats_hors) > 0:

            self.alert_label.setVisible(True)

            if is_video:
                winsound.Beep(1000, 150)

        else:

            self.alert_label.setVisible(False)

        # ================= RGB =================
        rgb_image = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        h, w, ch = rgb_image.shape

        bytes_per_line = ch * w

        qt_image = QImage(
            rgb_image.data,
            w,
            h,
            bytes_per_line,
            QImage.Format_RGB888
        )

        pixmap = QPixmap.fromImage(qt_image)

        # ================= FIX DISPLAY =================
        pixmap = pixmap.scaled(
            self.video_feed.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )

        self.video_feed.setPixmap(pixmap)

    # =====================================================
    # UPDATE STATS
    # =====================================================
    def update_stats_ui(
        self,
        in_zone,
        out_zone,
        total
    ):

        def dict_to_string(data):

            if not data:
                return "Aucun"

            return "\n".join(
                [
                    f"• {k} : {v}"
                    for k, v in data.items()
                ]
            )

        self.in_zone_labels.setText(
            dict_to_string(in_zone)
        )

        self.out_zone_labels.setText(
            dict_to_string(out_zone)
        )

        self.total_labels.setText(
            dict_to_string(total)
        )

    # =====================================================
    # CLOSE
    # =====================================================
    def closeEvent(self, event):

        self.cleanup_current_mode()

        event.accept()


# =====================================================
# RUN APP
# =====================================================
def run_app():

    app = QApplication(sys.argv)

    window = MainWindow()

    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    run_app()