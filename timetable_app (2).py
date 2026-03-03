import random
import json
import os
from datetime import datetime, timedelta
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button

days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
SETTINGS_FILE = "settings.json"

default_subjects = ["Maths", "Science", "English", "Tamil", "Social"]


def save_settings(data):
    with open(SETTINGS_FILE, "w") as f:
        json.dump(data, f)


def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r") as f:
            return json.load(f)
    return None


class TimeTableApp(App):

    def build(self):
        root = BoxLayout(orientation='vertical', padding=10, spacing=10)

        header = Label(
            text="📚 SMART SCHOOL TIMETABLE",
            font_size=22,
            size_hint_y=None,
            height=40
        )
        root.add_widget(header)

        saved = load_settings()

        self.subjects = saved["subjects"] if saved and "subjects" in saved else default_subjects.copy()

        # Time Inputs
        self.start_input = TextInput(
            text=saved["start"] if saved else "09:00",
            hint_text="Start Time (HH:MM)",
            size_hint_y=None, height=40
        )

        self.period_input = TextInput(
            text=str(saved["period"]) if saved else "45",
            hint_text="Period Duration (minutes)",
            size_hint_y=None, height=40
        )

        self.break_input = TextInput(
            text=str(saved["break"]) if saved else "10",
            hint_text="Short Break Duration",
            size_hint_y=None, height=40
        )

        self.period_count_input = TextInput(
            text=str(saved["period_count"]) if saved and "period_count" in saved else "8",
            hint_text="Number of Periods",
            size_hint_y=None, height=40
        )

        root.add_widget(self.start_input)
        root.add_widget(self.period_input)
        root.add_widget(self.break_input)
        root.add_widget(self.period_count_input)

        # Subject Input
        self.subject_input = TextInput(
            hint_text="Enter Subject Name",
            size_hint_y=None, height=40
        )

        add_btn = Button(text="Add Subject", size_hint_y=None, height=40)
        add_btn.bind(on_press=self.add_subject)

        remove_btn = Button(text="Remove Subject", size_hint_y=None, height=40)
        remove_btn.bind(on_press=self.remove_subject)

        root.add_widget(self.subject_input)
        root.add_widget(add_btn)
        root.add_widget(remove_btn)

        generate_btn = Button(
            text="Generate & Save Timetable",
            size_hint_y=None, height=45
        )
        generate_btn.bind(on_press=self.update_timetable)

        root.add_widget(generate_btn)

        # Output Area
        scroll = ScrollView()
        self.output = Label(size_hint_y=None)
        self.output.bind(texture_size=self.output.setter('size'))

        scroll.add_widget(self.output)
        root.add_widget(scroll)

        self.update_timetable(None)

        return root

    # Add Subject
    def add_subject(self, instance):
        new_subject = self.subject_input.text.strip()
        if new_subject and new_subject not in self.subjects:
            self.subjects.append(new_subject)
            self.subject_input.text = ""
            self.update_timetable(None)

    # Remove Subject
    def remove_subject(self, instance):
        subject = self.subject_input.text.strip()
        if subject in self.subjects:
            self.subjects.remove(subject)
            self.subject_input.text = ""
            self.update_timetable(None)

    # Update Timetable
    def update_timetable(self, instance):
        try:
            start_time = self.start_input.text
            period_minutes = int(self.period_input.text)
            break_minutes = int(self.break_input.text)
            period_count = int(self.period_count_input.text)

            save_settings({
                "start": start_time,
                "period": period_minutes,
                "break": break_minutes,
                "period_count": period_count,
                "subjects": self.subjects
            })

            self.output.text = self.generate_timetable(
                period_count,
                start_time,
                period_minutes,
                break_minutes
            )

        except:
            self.output.text = "Invalid Input! Please check values."

    # Generate Timetable
    def generate_timetable(self, total_periods,
                           start_time_str,
                           period_minutes,
                           break_minutes):

        text = ""

        for day in days:
            text += f"\n📅 {day}\n"

            current_time = datetime.strptime(start_time_str, "%H:%M")

            # Repeat subjects if fewer subjects than periods
            daily_subjects = []
            while len(daily_subjects) < total_periods:
                temp = self.subjects.copy()
                random.shuffle(temp)
                daily_subjects.extend(temp)

            daily_subjects = daily_subjects[:total_periods]

            for p in range(1, total_periods + 1):

                subject = daily_subjects[p - 1]
                end_time = current_time + timedelta(minutes=period_minutes)

                text += f"Period {p}: {subject} ({current_time.strftime('%H:%M')} - {end_time.strftime('%H:%M')})\n"

                current_time = end_time

                # 🍱 Lunch after 4th period (30 minutes fixed)
                if p == 4:
                    lunch_end = current_time + timedelta(minutes=30)
                    text += f"🍱 LUNCH BREAK ({current_time.strftime('%H:%M')} - {lunch_end.strftime('%H:%M')})\n"
                    current_time = lunch_end

                # ☕ Short break after every 2 periods (except after lunch)
                elif p % 2 == 0:
                    break_end = current_time + timedelta(minutes=break_minutes)
                    text += f"☕ SHORT BREAK ({current_time.strftime('%H:%M')} - {break_end.strftime('%H:%M')})\n"
                    current_time = break_end

            text += "\n"

        return text


if __name__ == "__main__":
    TimeTableApp().run()