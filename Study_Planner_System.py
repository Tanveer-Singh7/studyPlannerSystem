import tkinter as tk
from tkinter import ttk, messagebox
from pymongo import MongoClient


# Connect MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["study_planner"]
tasks_collection = db["tasks"]


class StudyPlannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Study Planner")
        self.root.geometry("700x500")
        self.root.configure(bg="#e6e6e6")

        # Setting the title 
        tk.Label(
            root,
            text="📚 Welcome to Tanveer's Study Planner System",
            font=("Georgia", 24, "bold"),
            bg="#260750",
            fg="white",
            pady=12
        ).pack(fill="x")

        # Createing Top Frame -----
        self.top_frame = tk.Frame(self.root, padx=10, pady=10, relief="ridge", bd=2)
        self.top_frame.pack(fill="x", pady=5)

        # Labels & Entries using loop 
        fields = ["Subject", "Task", "Deadline", "Priority"]
        self.entries = {}  # store all entry widgets

        for i, field in enumerate(fields):
            tk.Label(self.top_frame, text=field, font=("Verdana", 10, "bold")).grid(row=i//2, column=(i%2)*2, padx=5, pady=5, sticky="e")
            entry = tk.Entry(self.top_frame, font=("Verdana", 10), width=20)
            entry.grid(row=i//2, column=(i%2)*2+1, padx=5, pady=5)
            self.entries[field] = entry

        # Creating the Buttons 
        button_frame = tk.Frame(self.top_frame)
        button_frame.grid(row=2, column=0, columnspan=4, pady=10)

        buttons = [
            ("Add Task", "#4CAF50", self.add_task),
            ("Remove Task", "#C83732", self.remove_task),
            ("Update Task", "#EBC108", self.update_task),
            ("View All", "#34C0EB", self.view_tasks)
        ]

        for text, color, command in buttons:
            tk.Button(
                button_frame,
                text=text,
                bg=color,
                fg="white",
                font=("Verdana", 10, "bold"),
                command=command
            ).pack(side="left", padx=10)

        #  Bottom Frame (Table for displaying the task) 
        self.bottom_frame = tk.Frame(self.root)
        self.bottom_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.tree = ttk.Treeview(self.bottom_frame, columns=("Subject", "Task", "Deadline", "Priority"), show="headings")
        for col in ("Subject", "Task", "Deadline", "Priority"):
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", width=150)
        self.tree.pack(fill="both", expand=True)


    # Button Functions : for CRUD operations
    def add_task(self):
        task = {field: self.entries[field].get() for field in self.entries}
        if not all(task.values()):
            messagebox.showwarning("Warning", "Please fill all fields!")
            return
        tasks_collection.insert_one(task)
        self.view_tasks()
        messagebox.showinfo("Success", "Task Added!")

    def remove_task(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a task to remove")
            return
        task_data = self.tree.item(selected[0])["values"]
        tasks_collection.delete_one({"Subject": task_data[0], "Task": task_data[1]})
        self.view_tasks()
        messagebox.showinfo("Removed", "Task Deleted!")

    def update_task(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a task to update")
            return
        task_data = self.tree.item(selected[0])["values"]

        new_data = {field: self.entries[field].get() for field in self.entries}
        tasks_collection.update_one({"Subject": task_data[0], "Task": task_data[1]}, {"$set": new_data})
        self.view_tasks()
        messagebox.showinfo("Updated", "Task Updated!")

    def view_tasks(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for task in tasks_collection.find():
            self.tree.insert("", "end", values=(task["Subject"], task["Task"], task["Deadline"], task["Priority"]))



root = tk.Tk()
app = StudyPlannerApp(root)
root.mainloop()
