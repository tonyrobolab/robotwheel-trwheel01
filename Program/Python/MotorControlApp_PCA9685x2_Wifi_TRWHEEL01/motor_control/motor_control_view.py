# --------------------------------------------------------------------------------
#   File        motor_control_view.py
#
#   Version     v0.1  2026.03.09  Tony Kwon
#                   Initial revision
# --------------------------------------------------------------------------------

# --------------------------------------------------------------------------------
#   Import
# --------------------------------------------------------------------------------
import ast
import json
import os
import time
from PySide6.QtWidgets import (
    QWidget,
    QTabWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QGroupBox,
    QComboBox,
    QSlider,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView, 
    QCheckBox
)
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt

from .motor_control_model import Motor, MotorControlModel
from .interp import Interp

# --------------------------------------------------------------------------------
#   Class - MotorControlView
# --------------------------------------------------------------------------------
GROUPBOX_WIDTH = 450
    
class MotorControlView(QWidget):    
    def __init__(self, model):
        super().__init__()        
        self.model = model
        self.motor_cnt = model.get_motor_cnt()
        
        self.interp = Interp()
        self.init_ui()

    def init_ui(self):
        # 'Setup' tab        
        setup_tab_layout = QVBoxLayout()
        setup_tab_layout.addWidget(self.init_ui_network(), 0, Qt.AlignTop)
        setup_tab_layout.addWidget(self.init_ui_usercon(), 0, Qt.AlignTop)
        setup_tab_layout.addStretch()
        self.setup_tab = QWidget()
        self.setup_tab.setLayout(setup_tab_layout)

        # 'Motor' tab
        self.tick_edits = []
        self.up_buttons = []
        self.down_buttons = []
        self.ok_buttons = []
        self.tick_sliders = []
        
        motor_tab_layout = QHBoxLayout()
        if self.motor_cnt <= 8:
            motor_tab_layout.addLayout(self.init_ui_motor(0, self.motor_cnt))
            
        else:
            motor_tab_layout.addLayout(self.init_ui_motor(0, 8))
            motor_tab_layout.addLayout(self.init_ui_motor(8, self.motor_cnt))        
        pose_action_layout = QVBoxLayout()
        pose_action_layout.addWidget(self.init_ui_pose(), 0, Qt.AlignTop)
        pose_action_layout.addWidget(self.init_ui_action(), 0, Qt.AlignTop)
        pose_action_layout.addStretch()
        motor_tab_layout.addLayout(pose_action_layout)        
        self.motor_tab = QWidget()
        self.motor_tab.setLayout(motor_tab_layout)

        # 'Robot' tab        
        robot_tab_layout = QVBoxLayout()
        robot_tab_layout.addWidget(self.init_ui_robot_wheel_setup(), 0, Qt.AlignTop)
        robot_tab_layout.addWidget(self.init_ui_robot_wheel_control(), 0, Qt.AlignTop)
        robot_tab_layout.addStretch()
        self.robot_tab = QWidget()
        self.robot_tab.setLayout(robot_tab_layout)

        # Set tabs
        self.tabs = QTabWidget()
        self.tabs.addTab(self.setup_tab, 'Setup')
        self.tabs.addTab(self.motor_tab, 'Motor')
        self.tabs.addTab(self.robot_tab, 'Robot')
        
        # Root layout
        root_layout = QVBoxLayout()
        root_layout.addWidget(self.tabs)
        self.setLayout(root_layout)

    def init_ui_network(self):        
        # IP, Port
        self.network_ip_label = QLabel('IP')
        self.network_ip_edit = QLineEdit()
        self.network_ip_edit.setText('192.168.200.100')
        self.network_port_label = QLabel('Port')
        self.network_port_edit = QLineEdit()
        self.network_port_edit.setText('20000')
        ip_port_layout = QHBoxLayout()
        ip_port_layout.addWidget(self.network_ip_label)
        ip_port_layout.addWidget(self.network_ip_edit)
        ip_port_layout.addWidget(self.network_port_label)
        ip_port_layout.addWidget(self.network_port_edit)
        
        # Connect, Disconnect
        self.network_connect_button = QPushButton('Connect')
        self.network_connect_button.clicked.connect(self.on_network_connect_clicked)
        self.network_disconnect_button = QPushButton('Disconnect')
        self.network_disconnect_button.clicked.connect(self.on_network_disconnect_clicked)
        connect_disconnect_layout = QHBoxLayout()
        connect_disconnect_layout.addWidget(self.network_connect_button)
        connect_disconnect_layout.addWidget(self.network_disconnect_button)        

        layout = QVBoxLayout()
        layout.addLayout(ip_port_layout)
        layout.addLayout(connect_disconnect_layout)        

        group_box = QGroupBox('WiFi')        
        group_box.setLayout(layout)      
        group_box.setFixedWidth(GROUPBOX_WIDTH)
        #group_box.setFixedHeight(140)    
        
        return group_box

    def init_ui_usercon(self):
        # COM Port        
        self.com_port_label = QLabel('Port')
        self.com_port_combo = QComboBox()
        self.com_port_combo.addItems(['COM' + str(i) for i in range(1, 10)])
        self.com_port_combo.setCurrentText('COM3')
        com_port_layout = QHBoxLayout()
        com_port_layout.addWidget(self.com_port_label)
        com_port_layout.addWidget(self.com_port_combo)
        
        # Connect, Disconnect
        self.usercon_connect_button = QPushButton('Connect')
        self.usercon_connect_button.clicked.connect(self.on_usercon_connect_clicked)
        self.usercon_disconnect_button = QPushButton('Disconnect')
        self.usercon_disconnect_button.clicked.connect(self.on_usercon_disconnect_clicked)
        connect_disconnect_layout = QHBoxLayout()
        connect_disconnect_layout.addWidget(self.usercon_connect_button)
        connect_disconnect_layout.addWidget(self.usercon_disconnect_button)        
        
        # Checkbox
        self.usercon02_checkbox = QCheckBox("Robot Arm User Controller")
        self.usercon02_checkbox.setChecked(True)
        self.usercon03_checkbox = QCheckBox("Robot Wheel User Controller")
        self.usercon03_checkbox.setChecked(True)
        checkbox_layout = QVBoxLayout()
        checkbox_layout.addWidget(self.usercon02_checkbox)
        checkbox_layout.addWidget(self.usercon03_checkbox)
        
        # Start, Stop        
        self.usercon_start_button = QPushButton('Start')        
        self.usercon_start_button.clicked.connect(self.on_usercon_start_clicked)
        self.usercon_stop_button = QPushButton('Stop')
        self.usercon_stop_button.clicked.connect(self.on_usercon_stop_clicked)
        start_stop_layout = QHBoxLayout()
        start_stop_layout.addWidget(self.usercon_start_button)
        start_stop_layout.addWidget(self.usercon_stop_button)
        
        layout = QVBoxLayout()
        layout.addLayout(com_port_layout)
        layout.addLayout(connect_disconnect_layout)
        layout.addLayout(checkbox_layout)
        layout.addLayout(start_stop_layout)

        group_box = QGroupBox('User Controller')
        group_box.setLayout(layout) 
        group_box.setFixedWidth(GROUPBOX_WIDTH)
        
        return group_box

    def init_ui_motor(self, index1, index2):        
        motor_groupbox_layout = QVBoxLayout()
        for i in range(index1, index2):            
            motor_group_box = QGroupBox(f'Motor {(i + 1)}')
            motor_group_box.setFixedWidth(GROUPBOX_WIDTH)
            motor_group_box.setFixedHeight(90)            
            motor_layout = QVBoxLayout()

            motor_hlayout1 = QHBoxLayout()            
            tick_label = QLabel('Tick')
            tick_lineedit = QLineEdit()
            tick_lineedit.setText(str(self.model.get_tick_init(i)))
            up_button = QPushButton('▲')
            down_button = QPushButton('▼')
            ok_button = QPushButton('OK')            
            motor_hlayout1.addWidget(tick_label)
            motor_hlayout1.addWidget(tick_lineedit)
            motor_hlayout1.addWidget(up_button)
            motor_hlayout1.addWidget(down_button)
            motor_hlayout1.addWidget(ok_button)
            motor_layout.addLayout(motor_hlayout1)
            
            motor_hlayout2 = QHBoxLayout()
            tick_slider = QSlider(Qt.Horizontal)
            tick_slider.setRange(self.model.get_tick_min(i), self.model.get_tick_max(i))
            tick_slider.setValue(self.model.get_tick_init(i))
            motor_hlayout2.addWidget(tick_slider)
            motor_layout.addLayout(motor_hlayout2)
            
            motor_group_box.setLayout(motor_layout)
            motor_groupbox_layout.addWidget(motor_group_box, 0, Qt.AlignTop)

            self.tick_edits.append(tick_lineedit)
            self.up_buttons.append(up_button)
            self.down_buttons.append(down_button)
            self.ok_buttons.append(ok_button)
            self.tick_sliders.append(tick_slider)

            up_button.clicked.connect(lambda _, idx=i: self.on_motor_up_clicked(idx))
            down_button.clicked.connect(lambda _, idx=i: self.on_motor_down_clicked(idx))
            ok_button.clicked.connect(lambda _, idx=i: self.on_motor_ok_clicked(idx))
            tick_slider.valueChanged.connect(lambda value, idx=i: self.on_motor_slider_value_changed(idx, value))
        motor_groupbox_layout.addStretch()
        return motor_groupbox_layout

    def init_ui_pose(self):
        self.pose_count = 1
      
        pose_layout = QVBoxLayout()

        pose_name_layout = QHBoxLayout()
        name_label = QLabel('Name')
        self.pose_name_line_edit = QLineEdit()
        self.pose_name_line_edit.setText(f'Pose{self.pose_count}')
        self.add_pose_button = QPushButton('Add')
        pose_name_layout.addWidget(name_label)
        pose_name_layout.addWidget(self.pose_name_line_edit)
        pose_name_layout.addWidget(self.add_pose_button)        
        pose_layout.addLayout(pose_name_layout)

        self.pose_table_widget = QTableWidget()
        self.pose_table_widget.setColumnCount(2)
        self.pose_table_widget.setHorizontalHeaderLabels(['Name', 'Data'])
        self.pose_table_widget.horizontalHeader().setStretchLastSection(True)
        self.pose_table_widget.setColumnWidth(0, 100)
        pose_layout.addWidget(self.pose_table_widget)

        pose_do_add_to_action_layout = QHBoxLayout()
        self.do_button = QPushButton('Do')
        self.add_to_action_button = QPushButton('Add to Action')
        pose_do_add_to_action_layout.addWidget(self.do_button)
        pose_do_add_to_action_layout.addWidget(self.add_to_action_button)
        pose_layout.addLayout(pose_do_add_to_action_layout)
        
        pose_save_load_clear_layout = QHBoxLayout()
        self.pose_save_button = QPushButton('Save')
        self.pose_load_button = QPushButton('Load')
        self.pose_clear_button = QPushButton('Clear')
        pose_save_load_clear_layout.addWidget(self.pose_save_button)
        pose_save_load_clear_layout.addWidget(self.pose_load_button)
        pose_save_load_clear_layout.addWidget(self.pose_clear_button)
        pose_layout.addLayout(pose_save_load_clear_layout)
        
        pose_group_box = QGroupBox('Pose')
        pose_group_box.setLayout(pose_layout)
        pose_group_box.setFixedWidth(GROUPBOX_WIDTH)

        self.add_pose_button.clicked.connect(self.on_pose_add_clicked)
        self.do_button.clicked.connect(self.on_pose_do_clicked)
        self.add_to_action_button.clicked.connect(self.on_pose_add_to_action_clicked)
        self.pose_save_button.clicked.connect(self.on_pose_save_clicked)
        self.pose_load_button.clicked.connect(self.on_pose_load_clicked)
        self.pose_clear_button.clicked.connect(self.on_pose_clear_clicked)    
    
        return pose_group_box

    def init_ui_action(self):
        # Set 'Pose' GroupBox        
        action_layout = QVBoxLayout()
        
        action_step_interval_layout = QHBoxLayout()
        action_step_label = QLabel('Step')
        self.action_step_line_edit = QLineEdit()
        self.action_step_line_edit.setText('5')
        action_interval_label = QLabel('Interval [sec]')
        self.action_interval_line_edit = QLineEdit()
        self.action_interval_line_edit.setText('0.02')
        action_step_interval_layout.addWidget(action_step_label)
        action_step_interval_layout.addWidget(self.action_step_line_edit)
        action_step_interval_layout.addWidget(action_interval_label)
        action_step_interval_layout.addWidget(self.action_interval_line_edit)    
        action_layout.addLayout(action_step_interval_layout)
        
        self.action_table_widget = QTableWidget()
        self.action_table_widget.setColumnCount(2)
        self.action_table_widget.setHorizontalHeaderLabels(['Name', 'Data'])
        self.action_table_widget.setColumnWidth(0, 100)
        self.action_table_widget.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        action_layout.addWidget(self.action_table_widget)

        action_run_stop_layout = QHBoxLayout()
        self.action_run_button = QPushButton('Run')
        self.action_stop_button = QPushButton('Stop')
        action_run_stop_layout.addWidget(self.action_run_button)
        action_run_stop_layout.addWidget(self.action_stop_button)
        action_layout.addLayout(action_run_stop_layout)
        
        action_up_down_remove_layout = QHBoxLayout()
        self.action_up_button = QPushButton('▲')
        self.action_down_button = QPushButton('▼')
        self.action_remove_button = QPushButton('Remove')
        action_up_down_remove_layout.addWidget(self.action_up_button)
        action_up_down_remove_layout.addWidget(self.action_down_button)
        action_up_down_remove_layout.addWidget(self.action_remove_button)
        action_layout.addLayout(action_up_down_remove_layout)
        
        action_pose_save_load_clear_layout = QHBoxLayout()
        self.action_save_button = QPushButton('Save')
        self.action_load_button = QPushButton('Load')
        self.action_clear_button = QPushButton('Clear')
        action_pose_save_load_clear_layout.addWidget(self.action_save_button)
        action_pose_save_load_clear_layout.addWidget(self.action_load_button)
        action_pose_save_load_clear_layout.addWidget(self.action_clear_button)
        action_layout.addLayout(action_pose_save_load_clear_layout)
        
        action_group_box = QGroupBox('Action')
        action_group_box.setLayout(action_layout)
        action_group_box.setFixedWidth(GROUPBOX_WIDTH)

        self.action_run_button.clicked.connect(self.on_action_run_clicked)
        self.action_stop_button.clicked.connect(self.on_action_stop_clicked)
        self.action_up_button.clicked.connect(self.on_action_up_clicked)
        self.action_down_button.clicked.connect(self.on_action_down_clicked)
        self.action_remove_button.clicked.connect(self.on_action_remove_clicked)
        self.action_save_button.clicked.connect(self.on_action_save_clicked)
        self.action_load_button.clicked.connect(self.on_action_load_clicked)
        self.action_clear_button.clicked.connect(self.on_action_clear_clicked)        
        
        return action_group_box

    def init_ui_robot_wheel_setup(self):
        # speed max
        self.speed_max_label = QLabel('Speed Max')
        self.speed_max_edit = QLineEdit()
        self.speed_max_edit.setText('2000')
        speed_max_layout = QHBoxLayout()
        speed_max_layout.addWidget(self.speed_max_label)
        speed_max_layout.addWidget(self.speed_max_edit)

        # Speed delta
        self.speed_delta_label = QLabel('Speed Delta')
        self.speed_delta_edit = QLineEdit()
        self.speed_delta_edit.setText('20')
        speed_delta_layout = QHBoxLayout()
        speed_delta_layout.addWidget(self.speed_delta_label)
        speed_delta_layout.addWidget(self.speed_delta_edit)       

        # Set speed
        self.speed_set_button = QPushButton('Set')
        self.speed_set_button.clicked.connect(self.on_speed_set_button_clicked)
        speed_set_layout = QHBoxLayout()
        speed_set_layout.addWidget(self.speed_set_button)
        
        # Layout
        layout = QVBoxLayout()
        layout.addLayout(speed_max_layout)
        layout.addLayout(speed_delta_layout)
        layout.addLayout(speed_set_layout)
        
        # GroupBox
        group_box = QGroupBox('Robot Wheel Setup')
        group_box.setLayout(layout) 
        group_box.setFixedWidth(GROUPBOX_WIDTH)
        
        return group_box

    def init_ui_robot_wheel_control(self):
        robot_wheel_control_layout = QVBoxLayout()        
        
        font = QFont("Arial", 15)
        size = 65
        robot_wheel_control_layout1 = QHBoxLayout()
        robot_wheel_control_upleft_button = QPushButton('↖')
        robot_wheel_control_upleft_button.setFixedSize(size, size)
        robot_wheel_control_upleft_button.setFont(font)
        robot_wheel_control_up_button = QPushButton('↑')
        robot_wheel_control_up_button.setFixedSize(size, size)
        robot_wheel_control_up_button.setFont(font)
        robot_wheel_control_upright_button = QPushButton('↗')
        robot_wheel_control_upright_button.setFixedSize(size, size)
        robot_wheel_control_upright_button.setFont(font)
        robot_wheel_control_layout1.addWidget(robot_wheel_control_upleft_button)
        robot_wheel_control_layout1.addWidget(robot_wheel_control_up_button)
        robot_wheel_control_layout1.addWidget(robot_wheel_control_upright_button)
        robot_wheel_control_layout.addLayout(robot_wheel_control_layout1)
        
        robot_wheel_control_layout2 = QHBoxLayout()
        robot_wheel_control_left_button = QPushButton('←')
        robot_wheel_control_left_button.setFixedSize(size, size)
        robot_wheel_control_left_button.setFont(font)
        robot_wheel_control_stop1_button = QPushButton('⚫')
        robot_wheel_control_stop1_button.setFixedSize(size, size)
        robot_wheel_control_stop1_button.setFont(font)
        robot_wheel_control_right_button = QPushButton('→')
        robot_wheel_control_right_button.setFixedSize(size, size)
        robot_wheel_control_right_button.setFont(font)
        robot_wheel_control_layout2.addWidget(robot_wheel_control_left_button)
        robot_wheel_control_layout2.addWidget(robot_wheel_control_stop1_button)
        robot_wheel_control_layout2.addWidget(robot_wheel_control_right_button)
        robot_wheel_control_layout.addLayout(robot_wheel_control_layout2)
        
        robot_wheel_control_layout3 = QHBoxLayout()
        robot_wheel_control_downleft_button = QPushButton('↙')
        robot_wheel_control_downleft_button.setFixedSize(size, size)
        robot_wheel_control_downleft_button.setFont(font)
        robot_wheel_control_down_button = QPushButton('↓')
        robot_wheel_control_down_button.setFixedSize(size, size)
        robot_wheel_control_down_button.setFont(font)
        robot_wheel_control_downright_button = QPushButton('↘')
        robot_wheel_control_downright_button.setFixedSize(size, size)
        robot_wheel_control_downright_button.setFont(font)
        robot_wheel_control_layout3.addWidget(robot_wheel_control_downleft_button)
        robot_wheel_control_layout3.addWidget(robot_wheel_control_down_button)
        robot_wheel_control_layout3.addWidget(robot_wheel_control_downright_button)
        robot_wheel_control_layout.addLayout(robot_wheel_control_layout3)

        robot_wheel_control_layout4 = QHBoxLayout()
        robot_wheel_control_time_label = QLabel('Time')
        robot_wheel_control_time_edit = QLineEdit()
        robot_wheel_control_time_edit.setText('1')
        robot_wheel_control_run_button = QPushButton('Run')
        robot_wheel_control_stop2_button = QPushButton('Stop')
        robot_wheel_control_init_button = QPushButton('Init')
        robot_wheel_control_layout4.addWidget(robot_wheel_control_time_label)
        robot_wheel_control_layout4.addWidget(robot_wheel_control_time_edit)
        robot_wheel_control_layout4.addWidget(robot_wheel_control_run_button)
        robot_wheel_control_layout4.addWidget(robot_wheel_control_stop2_button)
        robot_wheel_control_layout4.addWidget(robot_wheel_control_init_button)
        robot_wheel_control_layout.addLayout(robot_wheel_control_layout4)
        
        robot_wheel_control_groupbox = QGroupBox('Robot Wheel Control')        
        robot_wheel_control_groupbox.setLayout(robot_wheel_control_layout)      
        robot_wheel_control_groupbox.setFixedWidth(GROUPBOX_WIDTH)
        robot_wheel_control_groupbox.setFixedHeight(300)           

        robot_wheel_control_upleft_button.clicked.connect(lambda _, idx=100: self.on_robot_wheel_control_upleft_button(idx))
        robot_wheel_control_up_button.clicked.connect(lambda _, idx=101: self.on_robot_wheel_control_up_button(idx))
        robot_wheel_control_upright_button.clicked.connect(lambda _, idx=102: self.on_robot_wheel_control_upright_button(idx))
        robot_wheel_control_left_button.clicked.connect(lambda _, idx=103: self.on_robot_wheel_control_left_button(idx))
        robot_wheel_control_stop1_button.clicked.connect(lambda _, idx=104: self.on_robot_wheel_control_stop_button(idx))
        robot_wheel_control_right_button.clicked.connect(lambda _, idx=105: self.on_robot_wheel_control_right_button(idx))
        robot_wheel_control_downleft_button.clicked.connect(lambda _, idx=106: self.on_robot_wheel_control_downleft_button(idx))
        robot_wheel_control_down_button.clicked.connect(lambda _, idx=107: self.on_robot_wheel_control_down_button(idx))
        robot_wheel_control_downright_button.clicked.connect(lambda _, idx=108: self.on_robot_wheel_control_downright_button(idx))
        robot_wheel_control_run_button.clicked.connect(lambda _, idx=109: self.on_robot_wheel_control_run_button(idx))
        robot_wheel_control_stop2_button.clicked.connect(lambda _, idx=110: self.on_robot_wheel_control_stop_button(idx))
        robot_wheel_control_init_button.clicked.connect(lambda _, idx=111: self.on_robot_wheel_control_init_button(idx))
    
        return robot_wheel_control_groupbox
    
    # ----------------------------------------
    # 'Setup' event
    # ----------------------------------------
    def on_network_connect_clicked(self):     
        ip = self.network_ip_edit.text().strip()
        port = int(self.network_port_edit.text())
        ret = self.model.connect(ip, port)
        if ret is True:
            print('Connect OK')
        else:
            print('Connect NG')
        
    def on_network_disconnect_clicked(self):
        ret = self.model.disconnect()
        if ret is True:
            print('Disconnect OK')
        else:
            print('Disconnect NG')

    def on_usercon_connect_clicked(self):
        print('User Controller Connect')
        self.model.usercon_connect(self.com_port_combo.currentText())

    def on_usercon_disconnect_clicked(self):
        print('User Controller Disconnect')
        self.model.usercon_disconnect()
        
    def on_usercon_start_clicked(self):
        print('User Controller Start')
        self.model.usercon_start(self.usercon02_checkbox.isChecked(), self.usercon03_checkbox.isChecked())

    def on_usercon_stop_clicked(self):
        print('User Controller Stop')
        self.model.usercon_stop()
        
    # ----------------------------------------
    # 'Motor' event
    # ----------------------------------------
    def on_motor_up_clicked(self, index):
        print('Motor' + str(index + 1)  + ' Up')
        value = int(self.tick_edits[index].text())
        value = value + 2
        self.model.set_tick(index, value)
        self.tick_edits[index].setText(str(value))
        self.tick_sliders[index].setValue(value)

    def on_motor_down_clicked(self, index):
        print('Motor' + str(index + 1)  + ' Down')
        value = int(self.tick_edits[index].text())
        value = value - 2
        self.model.set_tick(index, value)
        self.tick_edits[index].setText(str(value))
        self.tick_sliders[index].setValue(value)
    
    def on_motor_ok_clicked(self, index):    
        print('Motor' + str(index + 1)  + ' OK')
        value = int(self.tick_edits[index].text())
        self.model.set_tick(index, value)
        self.tick_sliders[index].setValue(value)
        
    def on_motor_slider_value_changed(self, index, value):
        print('Motor' + str(index + 1)  + ' Slider Value = ' + str(value))
        self.tick_edits[index].setText(str(value))
        self.model.set_tick(index, value)        
        self.model.rotate(index)

    # ----------------------------------------
    # 'Pose' event
    # ----------------------------------------
    def on_pose_add_clicked(self):
        print('Pose Add')
        pose_name = self.pose_name_line_edit.text().strip()
        if pose_name:
            value = [slider.value() for slider in self.tick_sliders]
            pose_data = str(value)

            row = self.pose_table_widget.rowCount()
            self.pose_table_widget.insertRow(row)
            self.pose_table_widget.setItem(row, 0, QTableWidgetItem(pose_name))
            self.pose_table_widget.setItem(row, 1, QTableWidgetItem(pose_data))

            self.pose_count += 1
            self.pose_name_line_edit.setText(f"Pose{self.pose_count}")

    def on_pose_do_clicked(self):
        print('Pose Do')
        selected_items = self.pose_table_widget.selectedItems()
        if not selected_items:
            print('Pose Do - No item selected')
            return

        row = selected_items[0].row()        
        data = json.loads(self.pose_table_widget.item(row, 1).text())  
        for index, value in enumerate(data):
            self.tick_sliders[index].setValue(value)       
        
    def on_pose_add_to_action_clicked(self):
        print('Pose Add to Action')
        selected_items = list(set(item.row() for item in self.pose_table_widget.selectedItems()))
        if not selected_items:
            print('Pose Add to Action - No item selected')
            return

        for row in selected_items:
            name = self.pose_table_widget.item(row, 0)
            data = self.pose_table_widget.item(row, 1)
            if name and data:
                row_position = self.action_table_widget.rowCount()
                self.action_table_widget.insertRow(row_position)
                self.action_table_widget.setItem(row_position, 0, QTableWidgetItem(name.text()))
                self.action_table_widget.setItem(row_position, 1, QTableWidgetItem(data.text()))        
        
    def on_pose_save_clicked(self):
        print('Pose Save')
        poses = []
        for row in range(self.pose_table_widget.rowCount()):
            name = self.pose_table_widget.item(row, 0)
            data = self.pose_table_widget.item(row, 1)
            if name and data:
                poses.append({
                    'name': name.text(),
                    'data': data.text()
                })        
        try:
            with open('Pose.json', 'w', encoding='utf-8') as f:
                json.dump(poses, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Pose Save Error - {e}")

    def on_pose_load_clicked(self):
        print('Pose Load')
        if not os.path.exists('Pose.json'):
            print('Pose.json File Not Found')
            return

        try:
            with open('Pose.json', 'r', encoding='utf-8') as f:
                poses = json.load(f)            
            if len(poses) < 1:
                print('Pose.json File Error')
                return                
            self.pose_table_widget.setRowCount(0)
            self.pose_count = 1

            for pose in poses:
                row = self.pose_table_widget.rowCount()
                self.pose_table_widget.insertRow(row)
                self.pose_table_widget.setItem(row, 0, QTableWidgetItem(pose['name']))           
                self.pose_table_widget.setItem(row, 1, QTableWidgetItem(pose['data']))           
                self.pose_count = self.pose_count + 1
            self.pose_name_line_edit.setText(f"Pose{self.pose_count}") 
        except Exception as e:
            print(f'Pose Load Error - {e}')
      
    def on_pose_clear_clicked(self):
        print('Pose Clear')
        self.pose_table_widget.setRowCount(0)
        self.pose_count = 1
        self.pose_name_line_edit.setText(f"Pose{self.pose_count}")

    # ----------------------------------------
    # 'Action' event
    # ----------------------------------------
    def on_action_run_clicked(self):
        print('Action Run')
        if self.action_table_widget.rowCount() < 2:
            print('Action Run - At least 2 Pose need')
            return        

        step = int(self.action_step_line_edit.text())
        interval = float(self.action_interval_line_edit.text())
        
        # Set motor data
        pose_list = []
        for row in range(self.action_table_widget.rowCount()):
            data = ast.literal_eval(self.action_table_widget.item(row, 1).text())
            pose_list.append(data)        
        data_list = self.interp.get_interp_lists(pose_list, step)

        # Rotate motor
        for i in range(len(data_list)):
            data = data_list[i]    
            for index, value in enumerate(data):
                if 8 <= index:
                    self.tick_sliders[index].setValue(value)
            time.sleep(interval)

    def on_action_stop_clicked(self):
        print('Action Stop')
        
    def on_action_up_clicked(self):
        print('Action Up')
        selected_rows = sorted(list(set(item.row() for item in self.action_table_widget.selectedItems())))
        if not selected_rows:
            print('Action Up - No item selected')
            return

        for row in selected_rows:
            if row > 0:
                current_row_data = [self.action_table_widget.item(row, col).text() for col in range(self.action_table_widget.columnCount())]                
                self.action_table_widget.insertRow(row - 1)                
                for col, data in enumerate(current_row_data):
                    self.action_table_widget.setItem(row - 1, col, QTableWidgetItem(data))                
                self.action_table_widget.removeRow(row + 1)                
                self.action_table_widget.selectRow(row - 1)

    def on_action_down_clicked(self):
        print('Action Down')
        selected_rows = sorted(list(set(item.row() for item in self.action_table_widget.selectedItems())), reverse=True)
        if not selected_rows:
            print('Action Down - No item selected')
            return

        for row in selected_rows:
            if row < self.action_table_widget.rowCount() - 1:
                current_row_data = [self.action_table_widget.item(row, col).text() for col in range(self.action_table_widget.columnCount())]                
                self.action_table_widget.insertRow(row + 2)                
                for col, data in enumerate(current_row_data):
                    self.action_table_widget.setItem(row + 2, col, QTableWidgetItem(data))                
                self.action_table_widget.removeRow(row)
                self.action_table_widget.selectRow(row + 1)

    def on_action_remove_clicked(self):
        print('Action Remove')
        selected_rows = sorted(list(set(item.row() for item in self.action_table_widget.selectedItems())), reverse=True)
        if not selected_rows:
            print('Action Remove - No item selected')
            return
        
        for row in selected_rows:
            self.action_table_widget.removeRow(row)

    def on_action_save_clicked(self):
        print('Action Save')
        actions = []
        for row in range(self.action_table_widget.rowCount()):
            name = self.action_table_widget.item(row, 0)
            data = self.action_table_widget.item(row, 1)
            if name and data:
                actions.append({
                    'name': name.text(),
                    'data': data.text(),
                })

        try:
            with open('Action.json', 'w', encoding='utf-8') as f:
                json.dump(actions, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f'Action Save Error - {e}')

    def on_action_load_clicked(self):
        print('Action Load')
        if not os.path.exists('Action.json'):
            print('Action.json file not found')
            return
            
        try:
            with open('Action.json', 'r', encoding='utf-8') as f:
                actions = json.load(f)
            if len(actions) < 2:
                print('Action.json File Error')
                return                 
            self.action_table_widget.setRowCount(0)

            for action in actions:
                row = self.action_table_widget.rowCount()
                self.action_table_widget.insertRow(row)
                self.action_table_widget.setItem(row, 0, QTableWidgetItem(action['name']))
                self.action_table_widget.setItem(row, 1, QTableWidgetItem(action['data']))                  

        except Exception as e:
            print(f'Action Load Error - {e}')
        
    def on_action_clear_clicked(self):
        print('Action Clear')
        self.action_table_widget.setRowCount(0)

    # ----------------------------------------
    # 'Robot Wheel Control' event
    # ----------------------------------------
    def on_speed_set_button_clicked(self, index):
        print('Speed Set')
        speed_max = int(self.speed_max_edit.text())
        speed_delta = int(self.speed_delta_edit.text())
        self.model.set_speed_max(speed_max)
        self.model.set_speed_delta(speed_delta)

    def on_robot_wheel_control_upleft_button(self, index):
        print('Motor Control Up Left')
        self.model.dcmotor_moveforward(2000, 4000)
        time.sleep(1)
        self.model.dcmotor_stop()
        
    def on_robot_wheel_control_up_button(self, index):
        print('Motor Control Up')
        self.model.dcmotor_moveforward(4000, 4000)
        time.sleep(1)
        self.model.dcmotor_stop()
        
    def on_robot_wheel_control_upright_button(self, index):
        print('Motor Control Up Right')
        self.model.dcmotor_moveforward(4000, 2000)
        time.sleep(1)
        self.model.dcmotor_stop()

    def on_robot_wheel_control_left_button(self, index):
        print('Motor Control Left')
        self.model.dcmotor_turnleft(4000)
        time.sleep(1)
        self.model.dcmotor_stop()
        
    def on_robot_wheel_control_stop_button(self, index):
        print('Motor Control Stop')
        self.model.dcmotor_stop()

    def on_robot_wheel_control_right_button(self, index):
        print('Motor Control Right')
        self.model.dcmotor_turnright(4000)
        time.sleep(1)
        self.model.dcmotor_stop()
        
    def on_robot_wheel_control_downleft_button(self, index):
        print('Motor Control Down Left')
        self.model.dcmotor_movebackward(2000, 4000)
        time.sleep(1)
        self.model.dcmotor_stop()
        
    def on_robot_wheel_control_down_button(self, index):
        print('Motor Control Down')
        self.model.dcmotor_movebackward(4000, 4000)
        time.sleep(1)
        self.model.dcmotor_stop()

    def on_robot_wheel_control_downright_button(self, index):
        print('Motor Control Down Right')
        self.model.dcmotor_movebackward(4000, 2000)
        time.sleep(1)
        self.model.dcmotor_stop()
        
    def on_robot_wheel_control_run_button(self, index):
        print('Motor Control Run')

    def on_robot_wheel_control_init_button(self, index):
        print('Motor Control Init')
        self.tick_sliders[0].setValue(0)
        self.tick_sliders[1].setValue(0)
        self.tick_sliders[2].setValue(0)
        self.tick_sliders[3].setValue(0)
        self.tick_sliders[4].setValue(0)
        self.tick_sliders[5].setValue(0)
        self.tick_sliders[6].setValue(0)
        self.tick_sliders[7].setValue(0)
        self.tick_sliders[8].setValue(408)
        self.tick_sliders[9].setValue(342)
        self.tick_sliders[10].setValue(410)        
        self.tick_sliders[11].setValue(392)
        self.tick_sliders[12].setValue(392)
   
    # ----------------------------------------
    # Key event
    # ----------------------------------------
    def keyPressEvent(self, event):
        if event.key() == 16777232:     # Keypad_7
            self.model.upleft()   
            
        elif event.key() == 16777235:   # Keypad_8
            self.model.up()
            
        elif event.key() == 16777238:   # Keypad_9
            self.model.upright()     
            
        elif event.key() == 16777234:   # Keypad_4
            self.model.left()  

        elif event.key() == 16777227:   # Keypad_5
            self.model.stop()
            
        elif event.key() == 16777236:   # Keypad_6
            self.model.right()
            
        elif event.key() == 16777233:   # Keypad_1
            self.model.downleft()
            
        elif event.key() == 16777237:   # Keypad_2
            self.model.down()
            
        elif event.key() == 16777239:   # Keypad_3
            self.model.downright()
            
    def keyReleaseEvent(self, event):
        if event.isAutoRepeat():
            return
        
        '''
        if event.key() == 16777232:
            print('Release7')
        elif event.key() == 16777235:
            print('Release8')   
        elif event.key() == 16777238:
            print('Release9')            
        elif event.key() == 16777234:
            print('Release4') 
        elif event.key() == 16777227:
            print('Release5') 
        elif event.key() == 16777236:
            print('Release6')            
        elif event.key() == 16777233:
            print('Release1') 
        elif event.key() == 16777237:
            print('Release2') 
        elif event.key() == 16777239:
            print('Release3')
        '''
