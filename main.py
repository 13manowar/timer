import sys
import resources_rc

from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QPixmap, QRegion
from PyQt5.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

class PomodoroAcrylic(QMainWindow):
    # Окно
    def __init__(self):
        # Родитель
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)   # Убираем рамку и делаем окно поверх остальных
        self.setAttribute(Qt.WA_TranslucentBackground)          # Включаем прозрачный фон
        self.resize(280, 400)
        self.build_ui()         # Интерфейс

        # IMAGES
        self.current_image = 1
        self.set_image(":/1.jpg")
        self.gifLabel.setMask(QRegion(self.gifLabel.rect(),QRegion.Ellipse))            # Делаем картинку круглой

        # IMAGE SWITCH
        self.image_timer = QTimer()         # Таймер смены картинки
        self.image_timer.timeout.connect(self.switch_image)
        self.image_timer.start(5 * 60 * 1000)           # Меняем картинку каждые 5 минут

        # TIMER
        self.work_minutes = 25
        self.time_left = self.work_minutes * 60         # Время в секундах
        self.stopwatch_mode = False
        self.sessions = 0
        self.timer = QTimer()           # Главный таймер
        self.timer.timeout.connect(self.tick)           # Таймер вызывает tick каждую секунду
        self.timeEdit.editingFinished.connect(self.disable_edit)            # Завершение редактирования времени

        # STATES
        self.playing = False
        self.paused = False

        # BUTTONS
        self.startButton.clicked.connect(self.start)
        self.pauseButton.clicked.connect(self.pause)
        self.resetButton.clicked.connect(self.reset)
        self.modeButton.clicked.connect(self.toggle_mode)
        self.topButton.clicked.connect(self.toggle_top)
        self.leftArrowButton.clicked.connect(self.decrease_minutes)
        self.rightArrowButton.clicked.connect(self.increase_minutes)
        self.topButton.setChecked(True)
        self.pauseButton.setText("ll")

        # TIME EDIT
        self.timeEdit.setReadOnly(True)     # Поле только для чтения
        self.timeEdit.mousePressEvent = self.enable_edit            # Включение редактирования по клику
        self.timeEdit.setCursorPosition(0)              # Курсор в начало
        self.timeEdit.selectionChanged.connect(self.lock_seconds_selection)             # Блокировка секунд
        self.drag_pos = None            # Позиция мыши
        self.update_ui()
        self.update_buttons()

    # UI
    def build_ui(self):
        self.centralwidget = QWidget()
        self.setCentralWidget(self.centralwidget)
        self.centralwidget.setStyleSheet("""
QWidget {
    color: white;
    font-family: Segoe UI;
    background-color: rgba(25,25,35,0);
}

QPushButton {
    min-width: 40px;
    max-width: 40px;

    min-height: 40px;
    max-height: 40px;

    border-radius: 14px;
    background-color: rgba(255,255,255,35);
    border: none;
    font-size: 22px;
}

QPushButton:hover {background-color: rgba(255,255,255,60);}

#pauseButton {background-color: rgba(255,255,255,35);}
#topButton:checked {background-color: rgba(120,180,255,180);}
#leftArrowButton,
#rightArrowButton {
    background: transparent;
    border: none;
    font-size: 22px;

    min-width: 28px;
    max-width: 28px;

    min-height: 28px;
    max-height: 28px;
}
#leftArrowButton:hover,
#rightArrowButton:hover {background-color: rgba(255,255,255,25);}
#timeEdit {
    font-size: 32px;
    background: transparent;
    border: none;
    color: white;
    font-weight: bold;
    text-align: center;
}
#gifLabel {
    border-radius: 100px;
    background: transparent;
}
""")
        main_layout = QVBoxLayout(self.centralwidget)

        # IMAGE
        image_layout = QHBoxLayout()
        self.gifLabel = QLabel()
        self.gifLabel.setObjectName("gifLabel")
        self.gifLabel.setFixedSize(200,200)
        self.gifLabel.setAlignment(Qt.AlignCenter)
        image_layout.addStretch()
        image_layout.addWidget(self.gifLabel)
        image_layout.addStretch()
        main_layout.addLayout(image_layout)

        # TIME
        time_layout = QHBoxLayout()
        self.leftArrowButton = QPushButton("◀")
        self.leftArrowButton.setObjectName("leftArrowButton")
        self.leftArrowButton.setFixedSize(28,28)
        self.timeEdit = QLineEdit("25:00")
        self.timeEdit.setObjectName("timeEdit")
        self.timeEdit.setFixedHeight(60)
        self.timeEdit.setMaximumWidth(92)
        self.timeEdit.setAlignment(Qt.AlignCenter)
        self.rightArrowButton = QPushButton("▶")
        self.rightArrowButton.setObjectName("rightArrowButton")
        self.rightArrowButton.setFixedSize(28,28)
        time_layout.addStretch()
        time_layout.addWidget(self.leftArrowButton)
        time_layout.addWidget(self.timeEdit)
        time_layout.addWidget(self.rightArrowButton)
        time_layout.addStretch()
        main_layout.addLayout(time_layout)

        # CONTROLS
        controls_layout = QHBoxLayout()
        self.startButton = QPushButton("▶")
        self.pauseButton = QPushButton()
        self.pauseButton.setObjectName("pauseButton")
        self.resetButton = QPushButton("↺")
        controls_layout.addWidget(self.startButton)
        controls_layout.addWidget(self.pauseButton)
        controls_layout.addWidget(self.resetButton)
        main_layout.addLayout(controls_layout)

        # BOTTOM
        bottom_layout = QHBoxLayout()
        self.sessionsLabel = QLabel("0")
        font = self.sessionsLabel.font()
        font.setPointSize(20)
        self.sessionsLabel.setFont(font)
        self.sessionsLabel.setFixedSize(40,40)
        self.sessionsLabel.setAlignment(Qt.AlignCenter)
        self.modeButton = QPushButton("Т")
        self.modeButton.setCheckable(True)
        self.topButton = QPushButton("↑")
        self.topButton.setObjectName("topButton")
        self.topButton.setCheckable(True)
        self.topButton.setChecked(True)
        bottom_layout.addWidget(self.sessionsLabel)
        bottom_layout.addWidget(self.modeButton)
        bottom_layout.addWidget(self.topButton)
        main_layout.addLayout(bottom_layout)

    # IMAGE
    def set_image(self, resource_name):
        pixmap = QPixmap(resource_name)             # Загружаем картинку
        pixmap = pixmap.scaled(
            self.gifLabel.width(),
            self.gifLabel.height(),
            Qt.KeepAspectRatioByExpanding,
            Qt.SmoothTransformation
        )
        self.gifLabel.setPixmap(pixmap)             # Показываем картинку

    # Смена картинки
    def switch_image(self):
        if self.current_image == 1:
            self.current_image = 2
            self.set_image(":/2.png")
        else:
            self.current_image = 1
            self.set_image(":/1.jpg")

    # Обновление цветов кнопок
    def update_buttons(self):           # Обновление цветов кнопок
        if self.playing:
            self.startButton.setStyleSheet("""
background-color:
rgba(120,180,255,180);
""")                    # Подсветка кнопки паузы
        else:
            self.startButton.setStyleSheet("")  # Обычный стиль кнопки
        if self.paused:
            self.pauseButton.setStyleSheet("""
background-color:
rgba(120,180,255,180);
""")
        else:
            self.pauseButton.setStyleSheet("")

    # Переключение режима
    def toggle_mode(self):
        self.timer.stop()
        self.playing = False
        self.paused = False
        if self.modeButton.isChecked():
            self.modeButton.setText("С")
            self.stopwatch_mode = True
            self.time_left = 0
        else:
            self.modeButton.setText("Т")
            self.stopwatch_mode = False
            self.time_left = (self.work_minutes * 60)                   # Возвращаем время
        self.update_buttons()
        self.update_ui()

    # Отпускание кнопки мыши
    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.drag_pos = None                    # Остановка перетаскивания

    # Включение редактирования времени
    def enable_edit(self, event):
        self.timeEdit.setReadOnly(False)
        self.timeEdit.setFocus()

    # Выключение редактирования
    def disable_edit(self):
        self.timeEdit.setReadOnly(True)

    # LOCK
    def lock_seconds_selection(self):
        text = self.timeEdit.text()
        if ":" not in text:
            return
        cursor = (self.timeEdit.cursorPosition())
        colon_index = text.index(":")
        if cursor > colon_index:
            self.timeEdit.setCursorPosition(colon_index)

    # Увеличение времени
    def increase_minutes(self):
        if self.stopwatch_mode:
            return
        self.work_minutes += 1
        self.time_left = (self.work_minutes * 60)
        self.update_ui()

    # Уменьшение времени
    def decrease_minutes(self):
        if self.stopwatch_mode:
            return
        if self.work_minutes > 1:               # Если больше 1 минуты
            self.work_minutes -= 1                  # Уменьшаем минуты
            self.time_left = (self.work_minutes * 60)                   # Обновляем секунды
            self.update_ui()

    # Поверх всех окон
    def toggle_top(self):
        enabled = self.topButton.isChecked()                # Проверяем кнопку
        self.setWindowFlag(Qt.WindowStaysOnTopHint, enabled)                # Включаем/выключаем поверх окон
        self.show()

    # Старт таймера
    def start(self):
        self.playing = True
        self.paused = False
        self.update_buttons()
        self.timer.start(1000)

    # Блокировка редактирования
    def disable_edit(self):
        text = self.timeEdit.text()
        try:
            m, s = map(int, text.split(":"))
            self.time_left = m * 60 + s
            self.work_minutes = m
        except:
            self.time_left = self.work_minutes * 60
        self.timeEdit.setReadOnly(True)
        self.update_ui()

    # Пауза таймера
    def pause(self):
        self.playing = False
        self.paused = True
        self.update_buttons()
        self.timer.stop()

    # Сброс таймера
    def reset(self):
        self.playing = False
        self.paused = False
        self.update_buttons()
        self.timer.stop()
        if self.stopwatch_mode:
            self.time_left = 0
        else:
            self.time_left = (self.work_minutes * 60)                   # Возвращаем рабочее время
        self.update_ui()

    # Выполняется каждую секунду
    def tick(self):
        if self.stopwatch_mode:
            self.time_left += 1
        else:
            if self.time_left > 0:                  # Если время еще осталось
               self.time_left -= 1                      # Уменьшаем время
            else:
                self.sessions += 1
                self.sessionsLabel.setText(str(self.sessions))
                QApplication.beep()                     # Системный звук
                QMessageBox.information(self,"Таймер","Время вышло!")
                self.reset()
        self.update_ui()

    # Обновление времени
    def update_ui(self):
        if self.stopwatch_mode:
            h = self.time_left // 3600                  # Часы
            m = (self.time_left % 3600) // 60                   # Минуты
            s = self.time_left % 60                 # Секунды
            if h > 0:
                self.timeEdit.setText(f"{h}:{m:02}:{s:02}")     # Формат часы:минуты:секунды
            else:
                self.timeEdit.setText(f"{m:02}:{s:02}")     # Формат минуты:секунды
        else:
            m = self.time_left // 60
            s = self.time_left % 60
            self.timeEdit.setText(f"{m:02}:{s:02}")     # Показываем время

    # MOUSE
    def mousePressEvent(self, e):
        if (e.button() == Qt.RightButton and self.gifLabel.geometry().contains(e.pos())):       # ПКМ по картинке
            msg = QMessageBox(self)     # Создаем окно сообщения
            msg.setWindowTitle("Выход")
            msg.setText("Закрыть таймер?")
            yes_button = msg.addButton("Да", QMessageBox.YesRole)
            msg.addButton("Нет",QMessageBox.NoRole)
            msg.exec_()     # Показываем окно
            if msg.clickedButton() == yes_button:
                self.close()
            return
        if e.button() == Qt.LeftButton:     # Если ЛКМ
            self.drag_pos = e.globalPos()       # Сохраняем позицию мыши

    # Перемещение окна
    def mouseMoveEvent(self, e):
        if self.drag_pos:
            delta = (e.globalPos() - self.drag_pos)     # Разница координат
            self.move(self.x() + delta.x(), self.y() + delta.y())       # Перемещаем окно
            self.drag_pos = e.globalPos()                   # Обновляем позицию мыши

if __name__ == "__main__":      # Точка входа
    app = QApplication(sys.argv)        # Создаем приложение
    w = PomodoroAcrylic()       # Создаем окно
    w.show()        # Показываем окно
    sys.exit(app.exec_())       # Запуск приложения