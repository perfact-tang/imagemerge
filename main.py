import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser
import customtkinter as ctk
from tkinterdnd2 import TkinterDnD, DND_ALL
from PIL import Image, ImageTk, ImageDraw

# Install dependencies:
# pip install customtkinter pillow tkinterdnd2

ctk.set_appearance_mode("Dark")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

class DraggableListFrame(ctk.CTkScrollableFrame):
    """
    A scrollable frame to display file paths.
    """
    def __init__(self, master, on_select=None, **kwargs):
        super().__init__(master, **kwargs)
        self.file_list = []
        self.selected_index = None
        self.on_select_callback = on_select
        self.buttons = []

    def add_file(self, file_path):
        if file_path in self.file_list:
            return
        self.file_list.append(file_path)
        self.refresh_list()

    def remove_selected(self):
        if self.selected_index is not None and 0 <= self.selected_index < len(self.file_list):
            del self.file_list[self.selected_index]
            self.selected_index = None
            self.refresh_list()
            if self.on_select_callback:
                self.on_select_callback(None)
    
    def clear_list(self):
        self.file_list = []
        self.selected_index = None
        self.refresh_list()
        if self.on_select_callback:
            self.on_select_callback(None)

    def move_up(self):
        if self.selected_index is not None and self.selected_index > 0:
            i = self.selected_index
            self.file_list[i], self.file_list[i-1] = self.file_list[i-1], self.file_list[i]
            self.selected_index -= 1
            self.refresh_list()
            self.select_item(self.selected_index)

    def move_down(self):
        if self.selected_index is not None and self.selected_index < len(self.file_list) - 1:
            i = self.selected_index
            self.file_list[i], self.file_list[i+1] = self.file_list[i+1], self.file_list[i]
            self.selected_index += 1
            self.refresh_list()
            self.select_item(self.selected_index)

    def select_item(self, index):
        self.selected_index = index
        # Update visual selection
        for i, btn in enumerate(self.buttons):
            if i == index:
                btn.configure(fg_color=("gray75", "gray25"))
            else:
                btn.configure(fg_color="transparent")
        
        if self.on_select_callback and 0 <= index < len(self.file_list):
            self.on_select_callback(self.file_list[index])

    def refresh_list(self):
        # Clear existing widgets
        for btn in self.buttons:
            btn.destroy()
        self.buttons = []

        for i, file_path in enumerate(self.file_list):
            filename = os.path.basename(file_path)
            # Create a button for each item to make it clickable
            btn = ctk.CTkButton(
                self, 
                text=filename, 
                anchor="w", 
                fg_color="transparent", 
                text_color=("black", "white"),
                command=lambda idx=i: self.select_item(idx)
            )
            btn.pack(fill="x", padx=5, pady=2)
            self.buttons.append(btn)
        
        # Restore selection if possible
        if self.selected_index is not None:
            if self.selected_index < len(self.buttons):
                self.select_item(self.selected_index)
            else:
                self.selected_index = None


class App(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self):
        super().__init__()
        self.TkdndVersion = TkinterDnD._require(self)
        
        self.title("Image Combiner")
        self.geometry("950x600")

        # Configure grid layout (2 columns, 1 row for main content)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Left Panel: File List ---
        self.left_panel = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.left_panel.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        self.left_panel.grid_rowconfigure(1, weight=1)

        self.lbl_files = ctk.CTkLabel(self.left_panel, text="Files (Drag & Drop here)", font=ctk.CTkFont(size=14, weight="bold"))
        self.lbl_files.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")

        self.file_list_frame = DraggableListFrame(self.left_panel, on_select=self.display_preview)
        self.file_list_frame.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")

        # Buttons for list control
        self.btn_frame = ctk.CTkFrame(self.left_panel, fg_color="transparent")
        self.btn_frame.grid(row=2, column=0, padx=10, pady=10, sticky="ew")
        
        self.btn_up = ctk.CTkButton(self.btn_frame, text="↑", width=40, command=self.file_list_frame.move_up)
        self.btn_up.pack(side="left", padx=5)
        
        self.btn_down = ctk.CTkButton(self.btn_frame, text="↓", width=40, command=self.file_list_frame.move_down)
        self.btn_down.pack(side="left", padx=5)

        self.btn_remove = ctk.CTkButton(self.btn_frame, text="Remove", width=60, fg_color="red", hover_color="darkred", command=self.file_list_frame.remove_selected)
        self.btn_remove.pack(side="right", padx=5)
        
        # Remove All Button
        self.btn_remove_all = ctk.CTkButton(self.left_panel, text="Remove All", fg_color="darkred", hover_color="#800000", command=self.file_list_frame.clear_list)
        self.btn_remove_all.grid(row=3, column=0, padx=10, pady=(0, 10), sticky="ew")


        # --- Right Panel: Preview & Controls ---
        self.right_panel = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.right_panel.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.right_panel.grid_rowconfigure(0, weight=1)
        self.right_panel.grid_columnconfigure(0, weight=1)

        # Preview Area
        self.preview_frame = ctk.CTkFrame(self.right_panel, fg_color=("gray90", "gray15"))
        self.preview_frame.grid(row=0, column=0, sticky="nsew", padx=0, pady=(0, 10))
        
        self.lbl_preview_image = ctk.CTkLabel(self.preview_frame, text="No Image Selected")
        self.lbl_preview_image.place(relx=0.5, rely=0.5, anchor="center")

        # Controls Area
        self.controls_frame = ctk.CTkFrame(self.right_panel)
        self.controls_frame.grid(row=1, column=0, sticky="ew", padx=0, pady=0)

        self.lbl_direction = ctk.CTkLabel(self.controls_frame, text="Direction:")
        self.lbl_direction.pack(side="left", padx=10, pady=10)

        self.direction_var = ctk.StringVar(value="vertical")
        self.radio_v = ctk.CTkRadioButton(self.controls_frame, text="Vertical", variable=self.direction_var, value="vertical")
        self.radio_v.pack(side="left", padx=10, pady=10)
        self.radio_h = ctk.CTkRadioButton(self.controls_frame, text="Horizontal", variable=self.direction_var, value="horizontal")
        self.radio_h.pack(side="left", padx=10, pady=10)
        
        # Separator Color
        self.separator_color = "gray" # Default
        self.btn_color = ctk.CTkButton(self.controls_frame, text="Separator Color", width=100, command=self.choose_color)
        self.btn_color.pack(side="left", padx=10, pady=10)
        
        self.color_indicator = ctk.CTkLabel(self.controls_frame, text="", width=20, height=20, fg_color=self.separator_color, corner_radius=5)
        self.color_indicator.pack(side="left", padx=(0, 10), pady=10)

        self.btn_generate = ctk.CTkButton(self.controls_frame, text="Export / Generate", command=self.generate_image, font=ctk.CTkFont(size=14, weight="bold"))
        self.btn_generate.pack(side="right", padx=20, pady=10)

        # --- Drag & Drop Setup ---
        self.drop_target_register(DND_ALL)
        self.dnd_bind('<<Drop>>', self.drop_event)

    def choose_color(self):
        color_code = colorchooser.askcolor(title="Choose Separator Color", initialcolor=self.separator_color)
        if color_code and color_code[1]:
            self.separator_color = color_code[1]
            self.color_indicator.configure(fg_color=self.separator_color)

    def drop_event(self, event):
        # Handle dropped files
        data = event.data
        files = self.parse_dnd_files(data)
        
        for f in files:
            if os.path.isdir(f):
                # If directory, add all images in it
                for root, _, filenames in os.walk(f):
                    for filename in filenames:
                        if self.is_image_file(filename):
                            self.file_list_frame.add_file(os.path.join(root, filename))
            elif os.path.isfile(f) and self.is_image_file(f):
                self.file_list_frame.add_file(f)

    def parse_dnd_files(self, data):
        if not data: return []
        
        paths = []
        current_path = ""
        in_braces = False
        for char in data:
            if char == '{':
                in_braces = True
            elif char == '}':
                in_braces = False
                if current_path:
                    paths.append(current_path)
                    current_path = ""
            elif char == ' ' and not in_braces:
                if current_path:
                    paths.append(current_path)
                    current_path = ""
            else:
                current_path += char
        if current_path:
            paths.append(current_path)
            
        return paths

    def is_image_file(self, filename):
        valid_extensions = ('.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tiff', '.gif')
        return filename.lower().endswith(valid_extensions)

    def display_preview(self, file_path):
        if not file_path or not os.path.exists(file_path):
            self.lbl_preview_image.configure(image=None, text="No Image Selected")
            return

        try:
            # Load and resize image for preview
            img = Image.open(file_path)
            
            # Calculate resize dimensions to fit in preview area
            # We need to get the size of the preview frame
            frame_width = self.preview_frame.winfo_width()
            frame_height = self.preview_frame.winfo_height()
            
            if frame_width < 10 or frame_height < 10:
                frame_width, frame_height = 400, 400 # Default fallback

            img_ratio = img.width / img.height
            frame_ratio = frame_width / frame_height

            if img_ratio > frame_ratio:
                new_width = frame_width - 20
                new_height = int(new_width / img_ratio)
            else:
                new_height = frame_height - 20
                new_width = int(new_height * img_ratio)

            img = img.resize((int(new_width), int(new_height)), Image.Resampling.LANCZOS)
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(new_width, new_height))
            
            self.lbl_preview_image.configure(image=ctk_img, text="")
        except Exception as e:
            self.lbl_preview_image.configure(image=None, text=f"Error loading image:\n{e}")

    def generate_image(self):
        files = self.file_list_frame.file_list
        if not files:
            messagebox.showwarning("No Files", "Please add images to the list first.")
            return

        direction = self.direction_var.get()
        separator_size = 10 # Thickness of the separator line
        
        try:
            images = [Image.open(f) for f in files]
            
            if direction == "vertical":
                # Max width, sum of heights + separators
                max_width = max(img.width for img in images)
                total_height = sum(img.height for img in images) + (len(images) - 1) * separator_size
                
                new_im = Image.new('RGB', (max_width, total_height), color=(255, 255, 255))
                draw = ImageDraw.Draw(new_im)
                
                y_offset = 0
                for i, img in enumerate(images):
                    x_offset = (max_width - img.width) // 2
                    new_im.paste(img, (x_offset, y_offset))
                    y_offset += img.height
                    
                    # Draw separator if not last image
                    if i < len(images) - 1:
                        draw.rectangle([0, y_offset, max_width, y_offset + separator_size], fill=self.separator_color)
                        y_offset += separator_size
                    
            else: # horizontal
                # Max height, sum of widths + separators
                max_height = max(img.height for img in images)
                total_width = sum(img.width for img in images) + (len(images) - 1) * separator_size
                
                new_im = Image.new('RGB', (total_width, max_height), color=(255, 255, 255))
                draw = ImageDraw.Draw(new_im)
                
                x_offset = 0
                for i, img in enumerate(images):
                    y_offset = (max_height - img.height) // 2
                    new_im.paste(img, (x_offset, y_offset))
                    x_offset += img.width
                    
                    # Draw separator if not last image
                    if i < len(images) - 1:
                        draw.rectangle([x_offset, 0, x_offset + separator_size, max_height], fill=self.separator_color)
                        x_offset += separator_size

            # Save dialog
            output_path = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg"), ("All files", "*.*")]
            )
            
            if output_path:
                new_im.save(output_path)
                messagebox.showinfo("Success", f"Image saved to:\n{output_path}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate image:\n{e}")

if __name__ == "__main__":
    app = App()
    app.mainloop()
