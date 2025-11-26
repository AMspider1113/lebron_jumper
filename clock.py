import tkinter as tk
import time

def update_clock():
    current_time = time.strftime("%H:%M:%S")
    label.config(text=current_time)
    root.after(1000, update_clock)  # call this function again after 1 second

root = tk.Tk()
root.title("Digital Clock")

label = tk.Label(root, font=("Arial", 50), bg="black", fg="lime")
label.pack(padx=50, pady=50)

update_clock()
root.mainloop()
