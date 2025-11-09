# to do app
import customtkinter as ctk
import os

tasks = []
vars = []
cbxWidgets = []

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("To-do List")
        self.geometry("900x600")

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.columnconfigure((0,1), weight= 1)
        self.rowconfigure((0,1,2), weight=0)
        modern_font = ("Segoe UI", 14)  # Windows default modern font

        #label
        self.label = ctk.CTkLabel(self, text="Name tasks", font=(modern_font, 24, "bold") )
        self.label.pack(pady=10)

        #entry for tasks
        self.task_entry = ctk.CTkEntry(self, placeholder_text="Enter task...", width=300, corner_radius=10, font=modern_font)
        self.task_entry.pack(pady=10)

        #error label
        self.lblError = ctk.CTkLabel(self, text="", text_color="red", font=modern_font)
        self.lblError.pack(pady=2)

        #button to start list
        self.start_btn = ctk.CTkButton(self, text="Start List", command=self.start_button, corner_radius=8, font=modern_font)
        self.start_btn.pack(pady=5)

        #load button
        self.btnload = ctk.CTkButton(self, text="Load List", command=self.load_list, corner_radius=8, font=modern_font)
        self.btnload.pack(pady=5)

        # frames
        self.button_frame = ctk.CTkFrame(self)
        self.label_frame = ctk.CTkFrame(self)
        self.big_frame = ctk.CTkFrame(self)

        # add button
        self.btnclick = ctk.CTkButton(self.button_frame, text="Add Task", command=lambda: self.addbutton_function(self.task_entry.get()), corner_radius=8, font=modern_font)
        # delete button
        self.btndelete = ctk.CTkButton(self.button_frame, text="Delete Finished Tasks", command=self.deletebutton_function, corner_radius=8,font=modern_font)
        # save button
        self.btnSave = ctk.CTkButton(self.button_frame, text="Save List", command=self.save_list, corner_radius=8, font=modern_font)

        # labels for sections
        self.lbltask = ctk.CTkLabel(self.label_frame, text="Tasks to do", font=modern_font)
        self.lblfintask = ctk.CTkLabel(self.label_frame, text="Tasks finished", font=modern_font)

        # scrollable frames
        self.task_frame = ctk.CTkScrollableFrame(self.big_frame, width=400, height=300)
        self.fin_task_frame = ctk.CTkScrollableFrame(self.big_frame, width=400, height=300)

    def start_button(self):
        name = self.task_entry.get()
        self.label.configure(text=name)
        self.button_frame.pack(pady=2)
        self.btnclick.pack(side="left", padx=5)
        self.btndelete.pack(side="left", padx=5)
        self.btnSave.pack(side="left", padx=5)

        self.label_frame.pack(pady=5)
        self.lbltask.pack(side="left", padx=160, anchor="center")
        self.lblfintask.pack(side="left", padx=160, anchor="center")

        self.big_frame.pack(pady=5)
        self.task_frame.pack(side="left", padx=5, pady=5)
        self.fin_task_frame.pack(side="right", padx=5, pady=5)

        self.task_entry.delete(0, "end")
        self.start_btn.destroy()
        self.btnload.destroy()

    def addbutton_function(self, task):
        global tasks, vars, cbxWidgets
        if task.strip() != "":
            var = ctk.BooleanVar(value=False)
            cbx = ctk.CTkCheckBox(self.task_frame, text=task, variable=var,command=self.show_completed)
            cbx.pack(pady=5)

            vars.append(var)
            cbxWidgets.append(cbx)
            tasks.append(task)
            self.show_completed()
            self.task_entry.delete(0, "end")
            self.lblError.configure(text="Task added", text_color="green")
            self.after(3000, lambda: self.lblError.configure(text=""))
        else:
            self.lblError.configure(text="Can't add blank task!", text_color="red")
            self.after(3000, lambda: self.lblError.configure(text=""))

    def show_completed(self):
        # clear finished frame
        for widget in self.fin_task_frame.winfo_children():
            widget.destroy()

        # show checked tasks
        for task, var in zip(tasks, vars):
            if var.get():
                lbldone = ctk.CTkLabel(self.fin_task_frame, text=task)
                lbldone.pack(pady=2)

    def deletebutton_function(self):
        global vars, tasks, cbxWidgets
        for i in reversed(range(len(tasks))):
            if vars[i].get():
                tasks.pop(i)
                vars.pop(i)
                cbxWidgets[i].destroy()
                cbxWidgets.pop(i)
        self.show_completed()
        self.lblError.configure(text="Finished tasks deleted successfully!", text_color="green")
        self.after(3000, lambda: self.lblError.configure(text=""))

    def save_list(self):
        folder = "saved_Lists"
        name = self.label.cget("text")   # safer than self.label._text
        os.makedirs(folder, exist_ok=True)
        filename = name + ".txt"
        counter = 1

        while os.path.exists(os.path.join(folder, filename)):
            filename = f"{name}_{counter}.txt"
            counter += 1
        filepath = os.path.join(folder, filename)

        with open(filepath, "w") as file:
            for task, var in zip(tasks, vars):
                status = "[x]" if var.get() else "[ ]"
                file.write(f"{status} {task}\n")

        print(f"Tasks saved to {filepath}")
        self.lblError.configure(text=f"File saved succesfully to {filepath}")
        self.after(3000, lambda: self.lblError.configure(text=""))

    def load_list(self):
        name = self.task_entry.get().strip()   # Get file name from entry
        if not name:
            self.lblError.configure(text="Please enter a list name to load!")
            return

        folder = "saved_Lists"
        os.makedirs(folder, exist_ok=True)
        filename = os.path.join(folder, name + ".txt")

        try:
            with open(filename, "r") as file:
                lines = file.readlines()

            # Clear old tasks before loading
            for widget in self.task_frame.winfo_children():
                widget.destroy()
            for widget in self.fin_task_frame.winfo_children():
                widget.destroy()
            tasks.clear()
            vars.clear()
            cbxWidgets.clear()

            # Add loaded tasks
            for line in lines:
                line = line.strip()
                if line.startswith("[x]"):
                    completed = True
                    task_name = line[3:].strip()
                elif line.startswith("[ ]"):
                    completed = False
                    task_name = line[3:].strip()
                else:
                    continue

                var = ctk.BooleanVar(value=completed)
                cbx = ctk.CTkCheckBox(self.task_frame, text=task_name, variable=var, command=self.show_completed)
                cbx.pack(pady=5)

                tasks.append(task_name)
                vars.append(var)
                cbxWidgets.append(cbx)

            self.show_completed()
            self.label.configure(text=name)  # Update list title
            self.lblError.configure(text="Loaded successfully!", text_color="green")
            self.after(3000, lambda: self.lblError.configure(text=""))
            self.start_button()

        except FileNotFoundError:
            self.lblError.configure(text=f"File '{name}.txt' not found!", text_color="red")


if __name__ == "__main__":
    app = App()
    app.mainloop()
