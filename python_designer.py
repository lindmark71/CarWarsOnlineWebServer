""" Python_Designer"""

#pylint: disable=attribute-defined-outside-init
#pylint: disable=line-too-long
#pylint: disable=too-many-arguments
#pylint: disable=too-many-positional-arguments
#pylint: disable=too-many-public-methods
#pylint: disable=too-many-branches
#pylint: disable=too-many-instance-attributes
#pylint: disable=too-many-locals
#pylint: disable=too-many-lines
#pylint: disable=too-many-statements
#pylint: disable=unused-argument
#pylint: disable=unused-wildcard-import
#pylint: disable=wildcard-import

#pylint: disable=fixme
#pylint: disable=missing-function-docstring
#pylint: disable=unused-import
#pylint: disable=unused-variable
#pylint: disable=c-extension-no-member
#pylint: disable=invalid-name

import os
import ast
import math
import tkinter as tk
from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from tkinter import filedialog
import re
from datetime import datetime
import webbrowser
from fpdf import FPDF

class Python_Designer():
    """Python_Designer class"""
    def __init__(self):
        """ Initial class, establish TKinter usage, labels, dropdowns and buttons"""
        self.datestamp: str = "11_01_2026"

        self.weapon_dropdown_objects = []
        self.weapon_qty_entry_objects = []
        self.weapon_qty_up_button_objects = []
        self.weapon_qty_down_button_objects = []
        
        # --- Crew area state (added) ---
        self.next_crew_id = 1
        self.crew_row_ids = []
     
        self.crew_dropdown_objects = []
        self.crew_dropdown_string_vars = []
     
        self.crew_driver_skill_string_vars = []
        self.crew_driver_skill_entry_objects = []
        self.crew_driver_skill_up_button_objects = []
        self.crew_driver_skill_down_button_objects = []
     
        self.crew_gunner_skill_string_vars = []
        self.crew_gunner_skill_entry_objects = []
        self.crew_gunner_skill_up_button_objects = []
        self.crew_gunner_skill_down_button_objects = []
     
        self.crew_handgunner_skill_string_vars = []
        self.crew_handgunner_skill_entry_objects = []
        self.crew_handgunner_skill_up_button_objects = []
        self.crew_handgunner_skill_down_button_objects = []
     
        self.crew_weight_label_objects = []
        self.crew_spaces_label_objects = []
        self.crew_delete_button_objects = []

        # This is where your delete button list tracker belongs:
        self.weapon_delete_button_objects = []
        self.weapon_dropdown_string_vars = []
        self.weapon_qty_string_vars = []
        self.weapon_ammo_qty_string_vars = []
        self.weapon_extra_mag_qty_string_vars = []
        self.weapon_mount_dropdown_string_vars = []
        self.weapon_ammo_qty_entry_objects = []
        self.weapon_ammo_qty_up_button_objects = []
        self.weapon_ammo_qty_down_button_objects = []
        self.weapon_extra_mag_qty_entry_objects = []
        self.weapon_extra_mag_qty_up_button_objects = []
        self.weapon_extra_mag_qty_down_button_objects = []
        self.weapon_mount_dropdown_objects = []
        self.weapon_cost_label_objects = []
        self.weapon_weight_label_objects = []
        self.weapon_spaces_label_objects = []
        self.weapon_dp_label_objects = []
        self.weapon_to_hit_label_objects = []
        self.weapon_damage_label_objects = []
        self.sub_weapon_dropdown_objects = []
        self.sub_weapon_dropdown_string_vars = []
    
        # --- Targeting Computer state (added) ---
        self.next_tc_id = 1
        self.tc_row_ids = []
        self.tc_rows_count = 0
     
        self.tc_dropdown_string_vars = []
        self.tc_dropdown_objects = []
        self.tc_qty_string_vars = []
        self.tc_qty_entry_objects = []
        self.tc_qty_up_button_objects = []
        self.tc_qty_down_button_objects = []
        self.tc_cost_label_objects = []
        self.tc_weight_label_objects = []
        self.tc_spaces_label_objects = []
        self.tc_notes_label_objects = []
        self.tc_crew_string_vars = []
        self.tc_crew_dropdown_objects = []
        self.tc_weapon_string_vars = []
        self.tc_weapon_dropdown_objects = []
        self.tc_delete_button_objects = []
     
        self.targeting_computers_list = []

        self.accessory_dropdown_string_vars = []
        self.accessory_qty_string_vars = []
        self.accessory_qty_up_button_objects = []
        self.accessory_qty_down_button_objects = []
        self.accessory_qty_entry_objects = []
        self.accessory_cost_label_objects = []
        self.accessory_weight_label_objects = []
        self.accessory_spaces_label_objects = []
        self.accessory_notes_label_objects = []
        self.accessory_hc_string_vars = []
        self.accessory_delete_button_objects = []

        self.links_combos = []
        self.link_row_ids = []
        self.next_link_id = 1
        self.link_label_objects = []
        self.link_entry_vars = []
        self.link_cost_label_objects = []

        self.crew_rows_count               = 0
        self.weapon_rows_count             = 0
        self.link_rows_count               = 0
        self.bt_rows_count                 = 0
        self.accessory_rows_count          = 0
        self.delete_btn_x                  = 940  # starting guess — see note below on tuning this

        #forced column widths
        self.grid_col_item_forced_width                 = 250
        self.grid_col_qty_forced_width                  = 0
        self.grid_left_up_button_forced_width           = 0
        self.grid_left_down_button_forced_width         = 0
        self.grid_right_qty_forced_width                = 0
        self.grid_right_up_button_forced_width          = 0
        self.grid_right_down_button_forced_width        = 0
        self.grid_col_weapon_ammo_entry_forced_width    = 0
        self.grid_col_weapon_ammo_qty_up_forced_width   = 0
        self.grid_col_weapon_ammo_qty_down_forced_width = 0
        self.grid_col_extra_mag_entry_forced_width      = 0
        self.grid_col_extra_mag_qty_up_forced_width     = 0
        self.grid_col_extra_mag_qty_down_forced_width   = 0
        self.grid_col_cost_forced_width                 = 0
        self.grid_col_weight_forced_width               = 0
        self.grid_col_spaces_forced_width               = 0
        self.grid_col_dp_forced_width                   = 0
        self.grid_col_max_weight_forced_width           = 0
        self.grid_col_power_factors_forced_width        = 0
        self.grid_col_base_mpg_forced_width             = 0
        self.grid_col_test_track_forced_width           = 0
        self.grid_col_test_track_numbers_forced_width   = 0
        self.grid_col_last_column_forced_width          = 0

        self.next_weapon_id = 1
        self.weapon_row_ids = []

        self.next_accessory_id = 1
        self.accessory_row_ids = []

        self.link_selections = []
        self.link_delete_button_objects = []

        self.bt_selections    = []
        self.bt_label_objects = []
        self.bt_facing        = []
        self.bt_entry_vars    = []
        self.bt_entry_fields  = []
        self.bt_delete_button_objects = []

        self.next_ca_id = 1
        self.ca_row_ids = []
        self.ca_dropdown_string_vars = []
        self.ca_dropdown_objects = []
        self.ca_facing_string_vars = []
        self.ca_cost_per_unit_string_vars = []
        self.ca_weight_per_unit_string_vars = []
        self.ca_spaces_qty_string_vars = []
        self.ca_spaces_qty_entry_objects = []
        self.ca_spaces_up_button_objects = []
        self.ca_spaces_down_button_objects = []
        self.ca_count_qty_string_vars = []
        self.ca_count_qty_entry_objects = []
        self.ca_count_up_button_objects = []
        self.ca_count_down_button_objects = []
        self.ca_cost_label_objects = []
        self.ca_weight_label_objects = []
        self.ca_space_label_objects = []
        self.ca_dp_label_objects = []
        self.ca_delete_button_objects = []

        self.set_columns()
        self.root = tk.Tk()
        self.root.state('zoomed')
        self.root.title(f"Python Car Wars Designer: Version {self.datestamp}") # Sets window title
        self.root.geometry("1600x800") # Sets window size
        self.current_file_path: str = ""
        self.is_cycle: bool = False
        self.is_loading: bool = False
        self.is_init: bool = True #There are whole slew of steps that don't need to happen if
                                   #we're just initializing the layout.  Turn off recalculate

        #Add drop down menus
        self.load_menus()
        
        self.gas_tank_dropdown = None     
        self.age_value: int = 0

        self.canvas_type = None
        self.main_frame = Frame(self.root)
        self.main_frame.pack(fill=BOTH, expand=1)
        # create a canvas
        self.my_canvas = Canvas(self.main_frame)
        self.my_canvas.pack(side=LEFT, fill=BOTH, expand=1)
        #add a scroll bar to the canvas
        self.my_scrollbar = Scrollbar(self.main_frame, orient=VERTICAL, command=self.my_canvas.yview)
        self.my_scrollbar.pack(side=RIGHT, fill=Y)
        self.horizontal_scrollbar = Scrollbar(self.main_frame, orient=HORIZONTAL, command=self.my_canvas.xview)
        self.horizontal_scrollbar.pack(side=BOTTOM, fill=X)
        #configure the canvas to have a scroll bar
        self.my_canvas.configure(yscrollcommand=self.my_scrollbar.set, xscrollcommand=self.horizontal_scrollbar.set)
        self.my_canvas.bind('<Configure>', lambda e: self.my_canvas.configure(scrollregion = self.my_canvas.bbox("all")))

        #create another frame inside the canvas
        self.second_frame = Frame(self.my_canvas)
        #add the new frame to a window in the canvas
        self.my_canvas.create_window((0,0), window=self.second_frame, anchor="nw")

        # Locate this existing line in your __init__:
        self.my_canvas.bind('<Configure>', lambda e: self.my_canvas.configure(scrollregion = self.my_canvas.bbox("all")))
        # 3. BINDINGS PASS: Link mouse wheel rotations across all operating systems
        # Windows & macOS mouse wheel events
        self.my_canvas.bind_all("<MouseWheel>", self._on_mouse_wheel_unified)
        
        # Linux mouse wheel up/down events
        self.my_canvas.bind_all("<Button-4>", self._on_mouse_wheel_unified)
        self.my_canvas.bind_all("<Button-5>", self._on_mouse_wheel_unified)

        # Create the crew framework partition
        self.crew_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.crew_container_frame.grid(row=self.crew_row, column=0, columnspan=30, sticky="nsew")

        # Create the weapons framework partition
        self.weapon_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.weapon_container_frame.grid(row=self.weapon_row, column=0, columnspan=30, sticky="nsew")

        # Create the targeting computer framework partition
        self.tc_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.tc_container_frame.grid(row=self.targeting_computer_row, column=0, columnspan=30, sticky="nsew")

        # Create the standalone Accessories framework partition row
        self.accessory_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.accessory_container_frame.grid(row=self.accessory_row, column=0, columnspan=30, sticky="nsew")

        # Create the standalone Links framework partition row
        self.links_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.links_container_frame.grid(row=self.links_row, column=0, columnspan=30, sticky="nsew")

        # Create the standalone Bumper Trigger framework partition row
        self.bt_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.bt_container_frame.grid(row=self.bumper_trigger_row, column=0, columnspan=30, sticky="nsew")

        # Create the standalone Component Armor framework partition row
        self.ca_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.ca_container_frame.grid(row=self.component_armor_row, column=0, columnspan=30, sticky="nsew")

        self.rb_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.rb_container_frame.grid(row=self.rocket_booster_row, column=0, columnspan=30, sticky="nsew")

        self.pe_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.pe_container_frame.grid(row=self.pe_row, column=0, columnspan=30, sticky="nsew")

        # Build column index lists to pass configurations cleanly
        column_indices = [
            (self.grid_col_item,                 self.grid_col_item_forced_width),
            (self.grid_col_qty,                  self.grid_col_qty_forced_width),
            (self.grid_left_up_button,           self.grid_left_up_button_forced_width),
            (self.grid_left_down_button,         self.grid_left_down_button_forced_width),
            (self.grid_right_qty,                self.grid_right_qty_forced_width),
            (self.grid_right_up_button,          self.grid_right_up_button_forced_width),
            (self.grid_right_down_button,        self.grid_right_down_button_forced_width),
            (self.grid_col_weapon_ammo_entry,    self.grid_col_weapon_ammo_entry_forced_width),
            (self.grid_col_weapon_ammo_qty_up,   self.grid_col_weapon_ammo_qty_up_forced_width),
            (self.grid_col_weapon_ammo_qty_down, self.grid_col_weapon_ammo_qty_down_forced_width),
            (self.grid_col_extra_mag_entry,      self.grid_col_extra_mag_entry_forced_width),
            (self.grid_col_extra_mag_qty_up,     self.grid_col_extra_mag_qty_up_forced_width),
            (self.grid_col_extra_mag_qty_down,   self.grid_col_extra_mag_qty_down_forced_width),
            (self.grid_col_cost,                 self.grid_col_cost_forced_width),
            (self.grid_col_weight,               self.grid_col_weight_forced_width),
            (self.grid_col_spaces,               self.grid_col_spaces_forced_width),
            (self.grid_col_dp,                   self.grid_col_dp_forced_width),
            (self.grid_col_max_weight,           self.grid_col_max_weight_forced_width),
            (self.grid_col_power_factors,        self.grid_col_power_factors_forced_width),
            (self.grid_col_base_mpg,             self.grid_col_base_mpg_forced_width),
            (self.grid_col_test_track,           self.grid_col_test_track_forced_width),
            (self.grid_col_test_track_numbers,   self.grid_col_test_track_numbers_forced_width),
            (self.grid_col_last_column,          self.grid_col_last_column_forced_width)
        ]

        # Apply minsize configurations globally
        for idx, width in column_indices:
            self.second_frame.columnconfigure(index=idx, minsize=width)
            self.weapon_container_frame.columnconfigure(index=idx, minsize=width)

        self.add_crew_btn = tk.Button(self.crew_container_frame, text="➕ Add Crew Row", command=self.add_new_crew_row, bg="#e1f5fe")
        self.add_crew_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)

        # PLACE THE BUTTON: Give it a high columnspan so it skips the wide first column boundaries!
        self.add_weapon_btn = tk.Button(self.weapon_container_frame, text="➕ Add Weapon Row", command=self.add_new_weapon_row_tactical, bg="#e1f5fe")
        self.add_weapon_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)

        self.add_tc_btn = tk.Button(self.tc_container_frame, text="➕ Add Targeting Computer Row",  command=self.add_new_tc_row, bg="#e1f5fe")
        self.add_tc_btn.grid(row=0, column=self.grid_col_item, sticky="w", padx=5, pady=5)

        # Build the layout placement action button matching application styling choices
        self.add_accessory_btn = tk.Button(self.accessory_container_frame, text="➕ Add Accessory Row", command=self.add_new_accessory_row, bg="#e1f5fe")
        self.add_accessory_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)

        # Build the layout placement action button matching application styling choices
        self.add_links_btn = tk.Button(self.links_container_frame, text="➕ Add Link Row", command=self.add_new_link_row, bg="#e1f5fe")
        self.add_links_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)

        # Build the layout placement action button matching application styling choices
        self.add_bumper_trigger_btn = tk.Button(self.bt_container_frame, text="➕ Add Bumper Trigger", command=self.add_new_bt_row, bg="#e1f5fe")
        self.add_bumper_trigger_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)

        # Build the layout placement action button matching application styling choices
        self.add_component_armor_btn = tk.Button(self.ca_container_frame, text="➕ Add Component Armor", command=self.add_new_ca_row, bg="#e1f5fe")
        self.add_component_armor_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)

        self.add_rb_btn = tk.Button(self.rb_container_frame, text="➕ Add Rocket Booster Row", command=self.add_new_rb_row, bg="#e1f5fe")
        self.add_rb_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)       

        self.add_pe_btn = tk.Button(self.pe_container_frame, text="➕ Add Personal Equipment Row", command=self.add_new_pe_row, bg="#e1f5fe")
        self.add_pe_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)
        
        self.next_rb_id = 1
        self.rb_row_ids = []
        self.rb_pounds_qty_string_vars = []
        self.rb_pounds_qty_entry_objects = []
        self.rb_pounds_up_button_objects = []
        self.rb_pounds_down_button_objects = []
        self.rb_facing_string_vars = []
        self.rb_cost_label_objects = []
        self.rb_weight_label_objects = []
        self.rb_space_label_objects = []
        self.rb_dp_label_objects = []
        self.rb_thrust_label_objects = []
        self.rb_delete_button_objects = []
        
        self.var_alternate_grenade_equivalent = tk.StringVar(value="0")
        self.age_value = 0
        self.next_pe_id = 1
        self.pe_row_ids = []
        self.pe_dropdown_string_vars = []
        self.pe_dropdown_objects = []
        self.pe_qty_string_vars = []
        self.pe_qty_entry_objects = []
        self.pe_qty_up_button_objects = []
        self.pe_qty_down_button_objects = []
        self.pe_hidden_name_string_vars = []
        self.pe_hidden_cost_string_vars = []
        self.pe_hidden_weight_string_vars = []
        self.pe_hidden_ge_string_vars = []
        self.pe_hidden_to_hit_string_vars = []
        self.pe_hidden_damage_string_vars = []
        self.pe_hidden_shots_string_vars = []
        self.pe_hidden_cps_string_vars = []
        self.pe_hidden_wps_string_vars = []
        self.pe_hidden_notes_string_vars = []
        self.pe_cost_label_objects = []
        self.pe_weight_label_objects = []
        self.pe_ge_label_objects = []
        self.pe_to_hit_label_objects = []
        self.pe_damage_label_objects = []
        self.pe_shots_label_objects = []
        self.pe_cps_label_objects = []
        self.pe_wps_label_objects = []
        self.pe_notes_label_objects = []
        self.pe_delete_button_objects = []
        self.pe_delete_button_objects = []
        
        # Start tracking count at 0 instead of drawing all 30 at startup
        self.accessory_rows_count = 0  

        self.add_labels_canvas(canvas_type=self.second_frame)
        self.add_dropdowns_canvas(canvas_type=self.second_frame)
        self.add_buttons_canvas(canvas_type=self.second_frame)
        self.get_component_armor_dictionaries()

        self.canvas_type = self.second_frame
        self.hide_electric_engine_options()
        self.hide_gas_engine_options()
        self.is_init = False

    def to_float(self, val, default: float = 0.0) -> float:
        """Convert to float, even if it's a string that's empty"""
        try:
            return float(val)
        except (ValueError, TypeError):
            return default

    def to_int(self, val, default: int = 0) -> int:
        try:
            return int(val)
        except (ValueError, TypeError):
            return default
    
    def add_delete_button(self, parent_frame, reference_widget, command, height=None):
        """Places a delete (X) button at a fixed X coordinate, aligned to reference_widget's
        actual pixel Y position, so it lines up across every section's independently-laid-out frame."""
        self.root.update_idletasks()
        y = reference_widget.winfo_y()

        btn = tk.Button(parent_frame, text="X", fg="white", bg="red", width=2, command=command)
        btn_width = btn.winfo_reqwidth()

        # Force the parent frame to be wide enough to fully contain a button placed at delete_btn_x —
        # place() doesn't expand the parent's own computed size, so without this, the button's
        # right edge can get clipped by the frame's actual boundary.
        spacer = tk.Frame(parent_frame, width=self.delete_btn_x + btn_width, height=1)
        spacer.place(x=0, y=0)
        spacer.lower()  # push it behind everything else so it's invisible

        if height is not None:
            btn.place(x=self.delete_btn_x, y=y, height=height)
        else:
            btn.place(x=self.delete_btn_x, y=y)
        return btn

    def load_menus(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        file_menu = tk.Menu(menubar, tearoff=0)  # tearoff=0 prevents detaching the menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        help_menu = tk.Menu(menubar, tearoff=0)

        menubar.add_cascade(label="File", menu=file_menu)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        menubar.add_cascade(label="Help", menu=help_menu)

        file_menu.add_command(label="New", command=self.menu_file_new)
        file_menu.add_command(label="Open", command=self.menu_file_open)
        file_menu.add_command(label="Print", command=self.menu_file_print)
        file_menu.add_command(label="Save", command=self.menu_file_save)
        file_menu.add_command(label="Save As", command=self.menu_file_save_as)
        file_menu.add_separator()  # Add a visual separator
        file_menu.add_command(label="Exit", command=self.menu_file_exit)

        help_menu.add_command(label="How Does This Work?", command=self.menu_help_how_does_this_work)
        help_menu.add_command(label="What's New", command=self.menu_help_whats_new)
        help_menu.add_command(label="What's Next", command=self.menu_help_whats_next)
        help_menu.add_command(label="About", command=self.menu_help_about)

    def menu_file_new(self, *args):
        # 1. Reset all your core vehicle configuration values safely
        self.selected_body.set('Body')
        self.selected_modifications.set('Modifications')
        self.selected_chassis.set('Chassis')
        self.selected_suspension.set('Suspension')
        self.selected_engine.set('Engine')
        self.var_engine_gas_super_charger.set(0)
        self.var_engine_gas_vp_turbo.set(0)
        self.var_engine_gas_tube_headers.set(0)
        self.var_engine_gas_blue_print.set(0)
        self.var_engine_gas_turbo.set(0)
        self.var_engine_electric_super_conductors.set(0)
        self.var_engine_electric_platnium_catalysts.set(0)
        self.var_engine_electric_extra_power_cells.set(0)
        self.selected_gas_tank.set('Gas Tank')
        self.var_gas_gallon_qty.set(0)
        self.var_front_tire_qty.set(0)
        self.var_rear_tire_qty.set(0)
        self.var_outer_armor_qty.set(0)
        self.var_inner_armor_qty.set(0)
        self.var_front_tire_steelbelting.set(0)
        self.var_front_tire_radial.set(0)
        self.var_front_tire_fireproof.set(0)
        self.var_front_tire_offroad.set(0)
        self.var_front_tire_racing_slick.set(0)
        self.var_rear_tire_steelbelting.set(0)
        self.var_rear_tire_radial.set(0)
        self.var_rear_tire_fireproof.set(0)
        self.var_rear_tire_offroad.set(0)
        self.var_rear_tire_racing_slick.set(0)
        self.selected_front_tire.set('Tires')
        self.selected_rear_tire.set('Tires')
        self.selected_outer_armor.set('Outer Armor')
        self.selected_inner_armor.set('Inner Armor')

        self.var_outer_front_armor_allocation_qty.set("0")
        self.var_outer_back_armor_allocation_qty.set("0")
        self.var_outer_left_armor_allocation_qty.set("0")
        self.var_outer_right_armor_allocation_qty.set("0")
        self.var_outer_top_armor_allocation_qty.set("0")
        self.var_outer_underbody_armor_allocation_qty.set("0")
        self.var_inner_front_armor_allocation_qty.set("0")
        self.var_inner_back_armor_allocation_qty.set("0")
        self.var_inner_left_armor_allocation_qty.set("0")
        self.var_inner_right_armor_allocation_qty.set("0")
        self.var_inner_top_armor_allocation_qty.set("0")
        self.var_inner_underbody_armor_allocation_qty.set("0")
        self.var_six_wheel_chassis.set("0")
        self.var_sloped_armor.set("0")
        self.var_alternate_grenade_equivalent.set("0")

        # A new design has no file yet -- otherwise File->Save would overwrite the last file opened
        self.current_file_path = ""

        # =====================================================================
        # CREW — full reset (destroy the old frame, don't stack a new one on top of it)
        # =====================================================================
        if hasattr(self, 'crew_container_frame') and self.crew_container_frame is not None:
            self.crew_container_frame.grid_forget()
            self.crew_container_frame.destroy()

        self.crew_rows_count = 0
        self.next_crew_id = 1
        self.crew_row_ids = []

        self.crew_dropdown_string_vars = []
        self.crew_dropdown_objects = []

        self.crew_driver_skill_string_vars = []
        self.crew_driver_skill_entry_objects = []
        self.crew_driver_skill_up_button_objects = []
        self.crew_driver_skill_down_button_objects = []
     
        self.crew_gunner_skill_string_vars = []
        self.crew_gunner_skill_entry_objects = []
        self.crew_gunner_skill_up_button_objects = []
        self.crew_gunner_skill_down_button_objects = []
     
        self.crew_handgunner_skill_string_vars = []
        self.crew_handgunner_skill_entry_objects = []
        self.crew_handgunner_skill_up_button_objects = []
        self.crew_handgunner_skill_down_button_objects = []
     
        self.crew_weight_label_objects = []
        self.crew_spaces_label_objects = []
        self.crew_delete_button_objects = []

        # Create the crew framework partition
        self.crew_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.crew_container_frame.grid(row=self.crew_row, column=0, columnspan=30, sticky="nsew")

        self.add_crew_btn = tk.Button(self.crew_container_frame, text="➕ Add Crew Row", command=self.add_new_crew_row, bg="#e1f5fe")
        self.add_crew_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)

        # =====================================================================
        # THE NEW ATOMIC RESET WEAPONS STEP
        # =====================================================================
        # 1. Completely destroy the weapon frame container and all widgets inside it!
        if hasattr(self, 'weapon_container_frame') and self.weapon_container_frame is not None:
            self.weapon_container_frame.grid_forget()
            self.weapon_container_frame.destroy()

        # 2. Re-create a clean, empty canvas sub-frame in its place
        self.weapon_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.weapon_container_frame.grid(row=self.weapon_row, column=0, columnspan=30, sticky="nsew")

        # 3. Clean up the underlying data memory values
        self.weapon_rows_count = 0
        self.next_weapon_id = 1
        self.weapon_row_ids = []
        self.weapon_dropdown_string_vars = []
        self.weapon_dropdown_objects = []
        self.weapon_qty_string_vars = []
        self.weapon_qty_entry_objects = []
        self.weapon_qty_up_button_objects = []
        self.weapon_qty_down_button_objects = []
        self.weapon_ammo_qty_string_vars = []
        self.weapon_ammo_qty_entry_objects = []
        self.weapon_ammo_qty_up_button_objects = []
        self.weapon_ammo_qty_down_button_objects = []
        self.weapon_extra_mag_qty_string_vars = []
        self.weapon_extra_mag_qty_entry_objects = []
        self.weapon_extra_mag_qty_up_button_objects = []
        self.weapon_extra_mag_qty_down_button_objects = []
        self.weapon_cost_label_objects = []
        self.weapon_weight_label_objects = []
        self.weapon_spaces_label_objects = []
        self.weapon_mount_dropdown_string_vars = []
        self.weapon_mount_dropdown_objects = []
        self.weapon_to_hit_label_objects = []
        self.weapon_damage_label_objects = []
        self.weapon_dp_label_objects = []
        self.sub_weapon_dropdown_string_vars = []
        self.sub_weapon_dropdown_objects = []
        self.weapon_delete_button_objects = []
        
        self.add_weapon_btn = tk.Button(self.weapon_container_frame, text="➕ Add Weapon Row", command=self.add_new_weapon_row_tactical, bg="#e1f5fe")
        self.add_weapon_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)
        ###End Weapons Section File->New

        # --- Targeting Computer state (added) ---
        if hasattr(self, 'tc_container_frame') and self.tc_container_frame is not None:
            self.tc_container_frame.grid_forget()
            self.tc_container_frame.destroy()

        self.next_tc_id = 1
        self.tc_row_ids = []
        self.tc_rows_count = 0
        self.tc_dropdown_string_vars = []
        self.tc_dropdown_objects = []
        self.tc_qty_string_vars = []
        self.tc_qty_entry_objects = []
        self.tc_qty_up_button_objects = []
        self.tc_qty_down_button_objects = []
        self.tc_cost_label_objects = []
        self.tc_weight_label_objects = []
        self.tc_spaces_label_objects = []
        self.tc_notes_label_objects = []
        self.tc_crew_string_vars = []
        self.tc_crew_dropdown_objects = []
        self.tc_weapon_string_vars = []
        self.tc_weapon_dropdown_objects = []
        self.tc_delete_button_objects = []

                # Create the targeting computer framework partition
        self.tc_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.tc_container_frame.grid(row=self.targeting_computer_row, column=0, columnspan=30, sticky="nsew")

        self.add_tc_btn = tk.Button(self.tc_container_frame, text="➕ Add Targeting Computer Row",  command=self.add_new_tc_row, bg="#e1f5fe")
        self.add_tc_btn.grid(row=0, column=self.grid_col_item, sticky="w", padx=5, pady=5)        

        ###Begin Accessory Section File->New
        if hasattr(self, 'accessory_container_frame') and self.accessory_container_frame is not None:
            self.accessory_container_frame.grid_forget()
            self.accessory_container_frame.destroy()
        
        self.accessory_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.accessory_container_frame.grid(row=self.accessory_row, column=self.grid_col_item, columnspan=30, sticky="nsew")
        
        self.accessory_row_ids = []
        self.next_accessory_id = 1
        self.accessory_rows_count = 0
        self.accessory_dropdown_string_vars = []
        self.accessory_qty_string_vars = []
        self.accessory_qty_up_button_objects = []
        self.accessory_qty_down_button_objects = []
        self.accessory_qty_entry_objects = []
        self.accessory_cost_label_objects = []
        self.accessory_weight_label_objects = []
        self.accessory_spaces_label_objects = []
        self.accessory_notes_label_objects = []
        self.accessory_hc_string_vars = []
        self.accessory_delete_button_objects = []

        # Build the layout placement action button matching application styling choices
        self.add_accessory_btn = tk.Button(self.accessory_container_frame, text="➕ Add Accessory Row", command=self.add_new_accessory_row, bg="#e1f5fe")
        self.add_accessory_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)
        ###End Accessory Section File=>New

        ###
        if hasattr(self, 'links_container_frame') and self.links_container_frame is not None:
            self.links_container_frame.grid_forget()
            self.links_container_frame.destroy()
        
        self.links_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.links_container_frame.grid(row=self.links_row, column=self.grid_col_item, columnspan=30, sticky="nsew")
        
        self.link_rows_count = 0
        self.next_link_id = 1
        self.link_row_ids = []
        self.link_selections = []
        self.link_label_objects = []
        self.link_entry_vars = []
        self.links_combos = []
        self.link_delete_button_objects = []
        self.link_cost_label_objects = []
        
        self.add_link_btn = tk.Button( self.links_container_frame, text="➕ Add Link Row", command=self.add_new_link_row, bg="#e1f5fe")
        self.add_link_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)
        
        # =====================================================================
        # BUMPER TRIGGERS — full reset
        # =====================================================================
        if hasattr(self, 'bt_container_frame') and self.bt_container_frame is not None:
            self.bt_container_frame.grid_forget()
            self.bt_container_frame.destroy()
        
        self.bt_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.bt_container_frame.grid(row=self.bumper_trigger_row, column=self.grid_col_item, columnspan=30, sticky="nsew")
        
        self.bt_selections = []
        self.bt_entry_vars = []
        self.bt_entry_fields = []
        self.bt_label_objects = []
        self.bt_facing = []
        self.bt_delete_button_objects = []
        
        self.add_bt_btn = tk.Button(self.bt_container_frame, text="➕ Add Bumper Trigger", command=self.add_new_bt_row, bg="#e1f5fe")
        self.add_bt_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)
        
        # =====================================================================
        # COMPONENT ARMOR — full reset
        # =====================================================================
        if hasattr(self, 'ca_container_frame') and self.ca_container_frame is not None:
            self.ca_container_frame.grid_forget()
            self.ca_container_frame.destroy()
        
        self.ca_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.ca_container_frame.grid(row=self.component_armor_row, column=self.grid_col_item, columnspan=30, sticky="nsew")
        
        self.next_ca_id = 1
        self.ca_row_ids = []
        self.ca_dropdown_string_vars = []
        self.ca_dropdown_objects = []
        self.ca_facing_string_vars = []
        self.ca_cost_per_unit_string_vars = []
        self.ca_weight_per_unit_string_vars = []
        self.ca_spaces_qty_string_vars = []
        self.ca_spaces_qty_entry_objects = []
        self.ca_spaces_up_button_objects = []
        self.ca_spaces_down_button_objects = []
        self.ca_count_qty_string_vars = []
        self.ca_count_qty_entry_objects = []
        self.ca_count_up_button_objects = []
        self.ca_count_down_button_objects = []
        self.ca_cost_label_objects = []
        self.ca_weight_label_objects = []
        self.ca_space_label_objects = []
        self.ca_dp_label_objects = []
        self.ca_delete_button_objects = []
        
        self.add_ca_btn = tk.Button(self.ca_container_frame, text="➕ Add Component Armor Row", command=self.add_new_ca_row, bg="#e1f5fe")
        self.add_ca_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)

        ### Begin Rocket Booster File->New
        if hasattr(self, 'rb_container_frame') and self.rb_container_frame is not None:
            self.rb_container_frame.grid_forget()
            self.rb_container_frame.destroy()
        
        self.rb_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.rb_container_frame.grid(row=self.rocket_booster_row, column=0, columnspan=30, sticky="nsew")
        
        self.next_rb_id = 1
        self.rb_row_ids = []
        self.rb_pounds_qty_string_vars = []
        self.rb_pounds_qty_entry_objects = []
        self.rb_pounds_up_button_objects = []
        self.rb_pounds_down_button_objects = []
        self.rb_facing_string_vars = []
        self.rb_cost_label_objects = []
        self.rb_weight_label_objects = []
        self.rb_space_label_objects = []
        self.rb_dp_label_objects = []
        self.rb_thrust_label_objects = []
        self.rb_delete_button_objects = []
        
        self.add_rb_btn = tk.Button(self.rb_container_frame, text="➕ Add Rocket Booster Row", command=self.add_new_rb_row, bg="#e1f5fe")
        self.add_rb_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)
        
        if hasattr(self, 'pe_container_frame') and self.pe_container_frame is not None:
            self.pe_container_frame.grid_forget()
            self.pe_container_frame.destroy()
        
        self.pe_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.pe_container_frame.grid(row=self.pe_row, column=0, columnspan=30, sticky="nsew")
        
        self.age_value = 0
        self.next_pe_id = 1
        self.pe_row_ids = []
        self.pe_dropdown_string_vars = []
        self.pe_dropdown_objects = []
        self.pe_qty_string_vars = []
        self.pe_qty_entry_objects = []
        self.pe_qty_up_button_objects = []
        self.pe_qty_down_button_objects = []
        self.pe_hidden_name_string_vars = []
        self.pe_hidden_cost_string_vars = []
        self.pe_hidden_weight_string_vars = []
        self.pe_hidden_ge_string_vars = []
        self.pe_hidden_to_hit_string_vars = []
        self.pe_hidden_damage_string_vars = []
        self.pe_hidden_shots_string_vars = []
        self.pe_hidden_cps_string_vars = []
        self.pe_hidden_wps_string_vars = []
        self.pe_hidden_notes_string_vars = []
        self.pe_cost_label_objects = []
        self.pe_weight_label_objects = []
        self.pe_ge_label_objects = []
        self.pe_to_hit_label_objects = []
        self.pe_damage_label_objects = []
        self.pe_shots_label_objects = []
        self.pe_cps_label_objects = []
        self.pe_wps_label_objects = []
        self.pe_notes_label_objects = []
        self.pe_delete_button_objects = []
        
        self.add_pe_btn = tk.Button(self.pe_container_frame, text="➕ Add Personal Equipment Row", command=self.add_new_pe_row, bg="#e1f5fe")
        self.add_pe_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)

        self.hide_electric_engine_options()
        self.hide_gas_engine_options()
        # 6. Synchronize screen layout bounds tracking pass
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
        self.my_canvas.yview_moveto(0)
        self.my_canvas.xview_moveto(0)
        self.recalculate()

    def menu_file_open(self, *args):
        potential_file_path = filedialog.askopenfilename()  # Open file selection dialog
        if potential_file_path:  # askopenfilename returns "" (not None) on Cancel
            self.menu_file_new()  # start from a clean slate, otherwise the new file's rows stack onto the old design's
            self.current_file_path = potential_file_path
            self.load_record(self.current_file_path)

    def menu_file_save(self, *args):
        if self.current_file_path == "":
            self.current_file_path = filedialog.asksaveasfilename()  # Open file selection dialog
        self.save_record(self.current_file_path)
        messagebox.showinfo("File Save", f"{self.current_file_path} saved.")

    def menu_file_save_as(self, *args):
        self.current_file_path = filedialog.asksaveasfilename()  # Open file selection dialog
        self.save_record(self.current_file_path)
        messagebox.showinfo("File Save As", f"{self.current_file_path} saved.")
    
    def menu_file_print(self, *args):
        output_dict: dict = {}
        output_dict["Body"] = ""
        var_sloped_armor: int = self.to_int(self.var_sloped_armor.get())
        if var_sloped_armor == 1:
            output_dict["Body"] += "Sloped "
        local_mod: str = str(self.selected_modifications.get())
        if local_mod not in ["No Mods", "Modifications"]:
            output_dict["Body"] += local_mod + " "
        output_dict["Body"] += str(self.selected_body.get())
        output_dict["Body_Name"] = str(self.selected_body.get())
        if self.to_int(self.var_six_wheel_chassis.get()) == 1:
            output_dict["Body"] += " with six wheel chassis"
        output_dict["Chassis"] = str(self.selected_chassis.get())
        output_dict["Suspension"] = str(self.selected_suspension.get())
        output_dict["Engine"] = str(self.selected_engine.get())
        if self.label_engine_type.cget("text") == "Gas":
            if self.to_int(self.var_engine_gas_super_charger.get()) == 1:
                output_dict["Engine"] += ", " + "SuperCharger"
            if self.to_int(self.var_engine_gas_vp_turbo.get()) == 1:
                output_dict["Engine"] += ", " + "Variable Pitch Turbo Charger"
            if self.to_int(self.var_engine_gas_tube_headers.get()) == 1:
                output_dict["Engine"] += ", " + "Tubular Headers"
            if self.to_int(self.var_engine_gas_blue_print.get()) == 1:
                output_dict["Engine"] += ", " + "Blueprinting"
            if self.to_int(self.var_engine_gas_turbo.get()) == 1:
                output_dict["Engine"] += ", " + "TurboCharger"
            output_dict["GasTank"] = str(self.selected_gas_tank.get())
            output_dict["GasQty"] = str(self.var_gas_gallon_qty.get())
            output_dict["GasDp"] = str(self.label_gas_tank_dp.cget("text"))
        else:
            if self.to_int(self.var_engine_electric_super_conductors.get()) == 1:
                output_dict["Engine"] += ", " + "Super Conductors"
            if self.to_int(self.var_engine_electric_platnium_catalysts.get()):
                output_dict["Engine"] += ", " + "Platnium Catalysts"
            if self.to_int(self.var_engine_electric_extra_power_cells.get()) == 1:
                output_dict["Engine"] += ", " + "Extra Power Cells"
    
        output_dict["Total_Cost"] = str(self.label_total_cost.cget("text"))
        output_dict["Total_Weight"] = str(self.label_total_weight.cget("text"))
        output_dict["Total_Space"] = str(self.label_total_space.cget("text"))
        output_dict["Final_Engine_MPG"] = str(self.label_final_engine_mpg.cget("text"))
        output_dict["Total_Power_Factors"] = str(self.label_total_power_factors.cget("text"))
        output_dict["Top_Speed"] = str(self.label_top_speed.cget("text"))
        output_dict["Max_Weight_Top_Speed"] = str(self.label_max_weight_top_speed.cget("text"))
        output_dict["Accel"] = str(self.label_accel.cget("text"))
        output_dict["Max_Accel"] = str(self.label_max_accel.cget("text"))
        output_dict["HC"] = str(self.label_max_hc.cget("text"))
        output_dict["MPG"] = str(self.label_final_engine_mpg.cget("text"))
        output_dict["Range"] = str(self.label_range.cget("text"))
        output_dict["Engine_Type"] = str(self.label_engine_type.cget("text"))
        output_dict["Engine_DP"] = str(self.label_engine_dp.cget("text"))
        output_dict["Outer_Armor_Name"] = str(self.selected_outer_armor.get())
        output_dict["Inner_Armor_Name"] = str(self.selected_inner_armor.get())
    
        if self.to_int(self.var_front_tire_qty.get()) > 0:
            output_dict["front_tire_dp"] = str(self.label_front_tire_dp.cget("text"))
            output_dict["front_tire_qty"] = str(self.var_front_tire_qty.get())
            output_dict["front_tire"] = ""
            if self.to_int(self.var_front_tire_steelbelting.get()) == 1:
                output_dict["front_tire"] += "Steelbelted" + " "
            if self.to_int(self.var_front_tire_radial.get()) == 1:
                output_dict["front_tire"] += "Radial" + " "
            if self.to_int(self.var_front_tire_fireproof.get()) == 1:
                output_dict["front_tire"] += "Fireproof" + " "
            if self.to_int(self.var_front_tire_offroad.get()) == 1:
                output_dict["front_tire"] += "OffRoad" + " "
            if self.to_int(self.var_front_tire_racing_slick.get()) == 1:
                output_dict["front_tire"] += "Racing Slicks" + " "
            output_dict["front_tire"] += str(self.selected_front_tire.get())
        if self.to_int(self.var_rear_tire_qty.get()) > 0:
            output_dict["rear_tire_dp"] = str(self.label_rear_tire_dp.cget("text"))
            output_dict["rear_tire_qty"] = str(int(self.var_rear_tire_qty.get()))
            output_dict["rear_tire"] = ""
            if self.to_int(self.var_rear_tire_steelbelting.get()) == 1:
                output_dict["rear_tire"] += "Steelbelted" + " "
            if self.to_int(self.var_rear_tire_radial.get()) == 1:
                output_dict["rear_tire"] += "Radial" + " "
            if self.to_int(self.var_rear_tire_fireproof.get()) == 1:
                output_dict["rear_tire"] += "Fireproof" + " "
            if self.to_int(self.var_rear_tire_offroad.get()) == 1:
                output_dict["rear_tire"] += "OffRoad" + " "
            if self.to_int(self.var_rear_tire_racing_slick.get()) == 1:
                output_dict["rear_tire"] += "Racing Slicks" + " "
            output_dict["rear_tire"] += str(self.selected_rear_tire.get())
        driver_gunner_count = 0
        passenger_count = 0
        for entry in self.crew_dropdown_string_vars:
            crew_title = entry.get()
            if crew_title in ["Driver", "Gunner"]:
                driver_gunner_count += 1
            elif crew_title in ["Passnger"]:
                passenger_count += 1
        output_dict["driver_gunner"] = str(driver_gunner_count)
        output_dict["passenger"] = str(passenger_count)
    
        output_dict["armor_outer_front_qty"]  = str(self.var_outer_front_armor_allocation_qty.get())
        output_dict["armor_outer_back_qty"]   = str(self.var_outer_back_armor_allocation_qty.get())
        output_dict["armor_outer_left_qty"]   = str(self.var_outer_left_armor_allocation_qty.get())
        output_dict["armor_outer_right_qty"]  = str(self.var_outer_right_armor_allocation_qty.get())
        output_dict["armor_outer_top_qty"]    = str(self.var_outer_top_armor_allocation_qty.get())
        output_dict["armor_outer_bottom_qty"] = str(self.var_outer_underbody_armor_allocation_qty.get())
    
        output_dict["armor_inner_front_qty"]  = str(self.var_inner_front_armor_allocation_qty.get())
        output_dict["armor_inner_back_qty"]   = str(self.var_inner_back_armor_allocation_qty.get())
        output_dict["armor_inner_left_qty"]   = str(self.var_inner_left_armor_allocation_qty.get())
        output_dict["armor_inner_right_qty"]  = str(self.var_inner_right_armor_allocation_qty.get())
        output_dict["armor_inner_top_qty"]    = str(self.var_inner_top_armor_allocation_qty.get())
        output_dict["armor_inner_bottom_qty"] = str(self.var_inner_underbody_armor_allocation_qty.get())
    
        # --- WEAPONS: now sourced from the dynamic lists, one dict entry per actual row ---
        for index in range(len(self.sub_weapon_dropdown_string_vars)):
            i = index + 1  # keep 1-based key numbering for compatibility with the template
            output_dict[f"weapon_{i}_qty"]    = self.weapon_qty_string_vars[index].get()
            output_dict[f"weapon_{i}_name"]   = self.sub_weapon_dropdown_string_vars[index].get()
            output_dict[f"weapon_{i}_facing"] = self.weapon_mount_dropdown_string_vars[index].get()
            output_dict[f"weapon_{i}_to_hit"] = self.weapon_to_hit_label_objects[index].cget("text")
            output_dict[f"weapon_{i}_damage"] = self.weapon_damage_label_objects[index].cget("text")
            output_dict[f"weapon_{i}_ammo"]   = self.weapon_ammo_qty_string_vars[index].get()
            output_dict[f"weapon_{i}_dp"]     = self.weapon_dp_label_objects[index].cget("text")
            output_dict[f"weapon_type_{i}"]   = self.weapon_dropdown_string_vars[index].get()
            output_dict[f"weapon_{i}_abbv"]   = self.get_weapon_abbv(category=output_dict[f"weapon_type_{i}"],
                                                                     drop_down_name=output_dict[f"weapon_{i}_name"])
    
        # --- TARGETING COMPUTERS ---
        for index in range (len(self.tc_dropdown_string_vars)):
            i = index + 1
            output_dict[f"tc_{i}_qty"] = self.tc_qty_string_vars[index].get()
            output_dict[f"tc_{i}_name"] = self.tc_dropdown_string_vars[index].get()
            output_dict[f"tc_{i}_cost"] = self.tc_cost_label_objects[index].cget("text")
            output_dict[f"tc_{i}_weight"] = self.tc_weight_label_objects[index].cget("text")
            output_dict[f"tc_{i}_space"] = self.tc_spaces_label_objects[index].cget("text")
            output_dict[f"tc_{i}_crew"] = self.tc_crew_string_vars[index].get()
            output_dict[f"tc_{i}_weapon"] = self.tc_weapon_string_vars[index].get()

        # --- ACCESSORIES ---
        for index in range(len(self.accessory_dropdown_string_vars)):
            i = index + 1
            output_dict[f"accessory_{i}_qty"]  = self.accessory_qty_string_vars[index].get()
            output_dict[f"accessory_{i}_name"] = self.accessory_dropdown_string_vars[index].get()
    
        # --- COMPONENT ARMOR --- (dp uses count qty, matching old semantics)
        for index in range(len(self.ca_dropdown_string_vars)):
            i = index + 1
            output_dict[f"ca_{i}_facing"] = self.ca_facing_string_vars[index].get()
            output_dict[f"ca_{i}_type"]   = self.ca_dropdown_string_vars[index].get()
            output_dict[f"ca_{i}_dp"]     = self.ca_count_qty_string_vars[index].get()
    
        # --- PERSONAL EQUIPMENT ---
        for index in range(len(self.pe_dropdown_string_vars)):
            i = index + 1
            output_dict[f"pe_name_{i}"] = self.pe_dropdown_string_vars[index].get()
            output_dict[f"pe_qty_{i}"]  = self.to_int(self.pe_qty_string_vars[index].get(), default=0)
    
        # --- ROCKET BOOSTERS --- (new section, not present in the old print export)
        for index in range(len(self.rb_pounds_qty_string_vars)):
            i = index + 1
            output_dict[f"rb_{i}_lbs"]    = self.rb_pounds_qty_string_vars[index].get()
            output_dict[f"rb_{i}_facing"] = self.rb_facing_string_vars[index].get()
            output_dict[f"rb_{i}_thrust"] = self.rb_thrust_label_objects[index].cget("text")
            output_dict[f"rb_{i}_dp"]     = self.rb_dp_label_objects[index].cget("text")

        # --- LINKS --- (converted from stable IDs back to display labels for print)
        id_to_label = {a["id"]: a["label"] for a in self.scan_available_firing_actions(include_links=True)}
        output_dict["links"] = []
        for i in range(len(self.link_selections)):
            chosen_ids = self.link_selections[i]
            if chosen_ids:
                display_items = [id_to_label.get(cid, cid) for cid in chosen_ids]
                output_dict["links"].append({
                    "link_index": i + 1,
                    "items": display_items,
                    "smart": self.link_qualifies_for_smart_link(chosen_ids),
                })
    
        # --- BUMPER TRIGGERS --- (new section, not present in the old print export)
        output_dict["bumper_triggers"] = []
        for i in range(len(self.bt_selections)):
            chosen_ids = self.bt_selections[i]
            if chosen_ids:
                display_items = [id_to_label.get(cid, cid) for cid in chosen_ids]
                output_dict["bumper_triggers"].append({
                    "bt_index": i + 1,
                    "facing": self.bt_facing[i].get() if i < len(self.bt_facing) else "",
                    "items": display_items
                })
    
        self.make_pdf(input_dict=output_dict)

    def menu_file_exit(self, *args):
        response = messagebox.askquestion('Exit Application', 'Do you really want to exit?')
        if response == 'yes':
            self.root.quit()

    def menu_help_how_does_this_work(self, *args):
        display_info: str = "How Does This Work?\n"
        display_info += "Welcome to the Python Car Wars Designer tool.\n"
        display_info += "\n"
        display_info += "Using dropdown list boxes, select vehicle body, modifications, chassis and suspension.\n"
        display_info += "\n"
        display_info += "Select engine and modifications, tires, crew, armor selections and allocations,\n"
        display_info += "\n"
        display_info += "Select buttons to add weapons, targeting computers, accessories, component armor, rocket boosters, personal equipment.\n"
        display_info += "\n"
        display_info += "Select weapons, count, ammo, extra magazines and facings.\n"
        display_info += "\n"
        display_info += "Select accessories.  Commonly used ones are towards the top of the list.\n"
        display_info += "\n"
        display_info += "Select component armor.  Select number of spaces protected, armor count, and facing.\n"
        display_info += "\n"
        display_info += "Select rocket boosters.  Confirm the accelration value is correct.\n"
        display_info += "\n"
        display_info += "Select personal equipent.\n"
        display_info += "\n"
        display_info += "Use 'File New' to start over.\n"
        display_info += "\n"
        display_info += "Use 'File Save' to save your progress to the current file.\n"
        display_info += "\n"
        display_info += "Use 'File Save As' to save your progress to a new file.\n"

        messagebox.showinfo("How Does This Work?", display_info)

    def menu_help_about(self, *args):
        messagebox.showinfo("About", f"Python Designer {self.datestamp}")

    def menu_help_whats_new(self, *args):
        display_info: str = "What's New with the Python Designer:\n"
        display_info += "\n"
        display_info += "1) Weapon listings have had their ToHit and Damage values displayed.\n"
        display_info += "\n"
        display_info += "2) The 'grenade equivalent' setting for personal equipment has been installed.\n"
        display_info += "\n"
        display_info += "3) A declaration that a design is overweight has been added to the Design Validity section.\n"
        display_info += "\n"
        display_info += "4) A bug appeared in the formatting of decimal values.  A new function was installed to formalize how numbers were presented.\n"
        display_info += "\n"
        display_info += "5) Prices for ranged personal weapons with a cost per shot have been adjusted to presume they are fully loaded.\n"
        display_info += "\n"
        display_info += "6) Every Accessory that, by game law, has a maximum allowed quantity is now being checked and reported as an invalid design if the amount selected exceeds that maximum limit.\n"
        display_info += "\n"
        display_info += "7) Updates to data formatting and position placement have improved the UI experience.\n"
        display_info += "\n"
        display_info += "8) Off-Road tires should increase the HC by 1 if on all tires, when off-road.  That has been included now.\n"
        display_info += "\n"
        display_info += "9) The File->Print menu option now generated a PDF file for the current status of a design.\n"
        display_info += "\n"
        display_info += "10) Vans over a certain weight lose one point of HC automatically.  Calculate for this.\n"
        display_info += "\n"
        display_info += "11) A new format allows for any number of crew, weapons, accessories, computers, links, bumper triggers, component armor, and personal equipment.\n"
        display_info += "\n"
        messagebox.showinfo("What's New", display_info)

    def menu_help_whats_next(self, *args):
        display_info: str = "What's Next with the Python Designer:\n"
        display_info += "\n"
        display_info += "1) What is next?  Trucks?  Planes?  Boats?  What would you like to see?\n"
        display_info += "\n"
        messagebox.showinfo("What's Next", display_info)

    def load_record(self, path: str):
        file_input_list: list = []
        file_incoming_entry: str = ""
        with open(path, "r", encoding="UTF-8") as input_file:
            file_incoming_entry = input_file.readline()

        file_input_list = ast.literal_eval(file_incoming_entry)

        dict_list = file_input_list[0]

        self.selected_body.set(                           dict_list['self.selected_body'])
        self.selected_modifications.set(                  dict_list['self.selected_modifications'])
        self.selected_chassis.set(                        dict_list['self.selected_chassis'])
        self.selected_suspension.set(                     dict_list['self.selected_suspension'])
        self.selected_engine.set(                         dict_list['self.selected_engine'])
        self.var_engine_gas_super_charger.set(            dict_list['self.var_engine_gas_super_charger'])
        self.var_engine_gas_vp_turbo.set(                 dict_list['self.var_engine_gas_vp_turbo'])
        self.var_engine_gas_tube_headers.set(             dict_list['self.var_engine_gas_tube_headers'])
        self.var_engine_gas_blue_print.set(               dict_list['self.var_engine_gas_blue_print'])
        self.var_engine_gas_turbo.set(                    dict_list['self.var_engine_gas_turbo'])
        self.var_engine_electric_super_conductors.set(    dict_list['self.var_engine_electric_super_conductors'])
        self.var_engine_electric_platnium_catalysts.set(  dict_list['self.var_engine_electric_platnium_catalysts'])
        self.var_engine_electric_extra_power_cells.set(   dict_list['self.var_engine_electric_extra_power_cells'])
        self.selected_gas_tank.set(                       dict_list['self.selected_gas_tank'])
        self.var_gas_gallon_qty.set(                      dict_list['self.var_gas_gallon_qty'])
        self.var_front_tire_qty.set(                      dict_list['self.var_front_tire_qty'])
        self.var_rear_tire_qty.set(                       dict_list['self.var_rear_tire_qty'])
        self.var_outer_armor_qty.set(                     dict_list['self.var_outer_armor_qty'])
        self.var_inner_armor_qty.set(                     dict_list['self.var_inner_armor_qty'])
        self.var_front_tire_steelbelting.set(             dict_list['self.var_front_tire_steelbelting'])
        self.var_front_tire_radial.set(                   dict_list['self.var_front_tire_radial'])
        self.var_front_tire_fireproof.set(                dict_list['self.var_front_tire_fireproof'])
        self.var_front_tire_offroad.set(                  dict_list['self.var_front_tire_offroad'])
        self.var_front_tire_racing_slick.set(             dict_list['self.var_front_tire_racing_slick'])
        self.var_rear_tire_steelbelting.set(              dict_list['self.var_rear_tire_steelbelting'])
        self.var_rear_tire_radial.set(                    dict_list['self.var_rear_tire_radial'])
        self.var_rear_tire_fireproof.set(                 dict_list['self.var_rear_tire_fireproof'])
        self.var_rear_tire_offroad.set(                   dict_list['self.var_rear_tire_offroad'])
        self.var_rear_tire_racing_slick.set(              dict_list['self.var_rear_tire_racing_slick'])
        self.selected_front_tire.set(                     dict_list['self.selected_front_tire'])
        self.selected_rear_tire.set(                      dict_list['self.selected_rear_tire'])
        self.selected_outer_armor.set(                    dict_list['self.selected_outer_armor'])
        self.selected_inner_armor.set(                    dict_list['self.selected_inner_armor'])

        # --- FIXED RESTORE WEAPONS WITH REBUILT INTERACTIVE DROPDOWNS ---
        # 1. ACTIVATE LOGICAL LOADING SAFEGUARDS
        self.is_loading = True

        # Loading Crew
        crew_index = 0
        while f"self.crew_title_{crew_index}" in dict_list:
            self.add_new_crew_row()
 
            title_val = dict_list[f"self.crew_title_{crew_index}"]
            self.crew_dropdown_string_vars[crew_index].set(title_val)
            # fires the title dropdown's trace -> recalculates weight/spaces for this row
 
            driver_key = f"self.crew_skill_driver_{crew_index}"
            if driver_key in dict_list:
                self.crew_driver_skill_string_vars[crew_index].set(dict_list[driver_key])
 
            gunner_key = f"self.crew_skill_gunner_{crew_index}"
            if gunner_key in dict_list:
                self.crew_gunner_skill_string_vars[crew_index].set(dict_list[gunner_key])
 
            handgunner_key = f"self.crew_skill_handgunner_{crew_index}"
            if handgunner_key in dict_list:
                self.crew_handgunner_skill_string_vars[crew_index].set(dict_list[handgunner_key])
 
            crew_index += 1

        #While unexpected, it is perfectly legal for a vehicle to have no vehicular weapons.
        #We will search the dictionary until we don't find a weapon slot, and then we are done
        potential_index: int = 0
        loop_stop: bool = False
        while not loop_stop:
            if dict_list.get(f"self.selected_weapon_alt_{potential_index}") is not None: #We're off to the races
                self.add_new_weapon_row_tactical() #This makes slots of TKinter StringVars in dictionaries
                category        = dict_list[f"self.selected_weapon_alt_{potential_index}"]
                self.on_weapon_category_changed(
                    selected_category=category, 
                    row_number=potential_index+1, 
                    cluster_frame=self.weapon_container_frame) #This fills in the member lists
                
                selected_weapon = dict_list[f"self.selected_sub_weapon_{potential_index}_canvas"]
                weapon_qty      = dict_list[f"self.var_sub_weapon_{potential_index}_qty"]
                ammo_qty        = dict_list[f"self.var_sub_weapon_ammo_{potential_index}_qty"]
                extra_mags      = dict_list[f"self.var_sub_weapon_extra_mags_{potential_index}_qty"]
                facing          = dict_list[f"self.weapon_armor_facing_{potential_index}"]
                to_hit_str      = dict_list[f"self.label_sub_weapon_{potential_index}_tohit"]
                damage_str      = dict_list[f"self.label_sub_weapon_{potential_index}_damage"]
                dp_str          = dict_list[f"self.label_hidden_sub_weapon_{potential_index}_dp"]
                obj_temp = self.weapon_dropdown_string_vars[potential_index]
                obj_temp.set(category)
                obj_temp = self.sub_weapon_dropdown_string_vars[potential_index]
                obj_temp.set(selected_weapon)
                obj_temp = self.weapon_qty_string_vars[potential_index]
                obj_temp.set(weapon_qty)
                obj_temp = self.weapon_ammo_qty_string_vars[potential_index]
                obj_temp.set(ammo_qty)
                obj_temp = self.weapon_extra_mag_qty_string_vars[potential_index]
                obj_temp.set(extra_mags)
                obj_temp = self.weapon_mount_dropdown_string_vars[potential_index]
                obj_temp.set(facing)
                obj_temp = self.weapon_to_hit_label_objects[potential_index]
                obj_temp.configure(text=to_hit_str)
                obj_temp = self.weapon_damage_label_objects[potential_index]
                obj_temp.configure(text=damage_str)
                obj_temp = self.weapon_dp_label_objects[potential_index]
                obj_temp.configure(text=dp_str)
                self.is_loading = False
                self.on_select_sub_weapon_unified(row_number=potential_index + 1)
                self.is_loading = True
                potential_index += 1
            else:
                loop_stop = True
        ########################################################        
        # Loading Accessories
        potential_index  = 0
        loop_stop: bool = False
        while not loop_stop:
            if dict_list.get(f"self.selected_accessory_{potential_index}") is not None: #We're off to the races
                self.add_new_accessory_row() #This makes slots of TKinter StringVars in dictionaries
                category        = dict_list[f"self.selected_accessory_{potential_index}"]
                
                qty      = dict_list[f"self.accessory_{potential_index}_qty"]
                notes    = dict_list[f"self.accessory_notes_{potential_index}"]
                obj_temp = self.accessory_dropdown_string_vars[potential_index]
                obj_temp.set(category)
                obj_temp = self.accessory_qty_string_vars[potential_index]
                obj_temp.set(qty)
                obj_temp = self.accessory_notes_label_objects[potential_index]
                obj_temp.configure(text=notes)
                self.is_loading = False
                self.on_select_accessory_unified(row_number=potential_index+2) # +2 matches the row numbering the accessory traces use
                self.is_loading = True
                potential_index += 1
            else:
                loop_stop = True

        # Loading links
        # --- RESTORE LINKS ---
        # Build an id -> label lookup from current weapon/accessory state.
        # This assumes weapons and accessories have already been loaded/recreated
        # BEFORE this block runs, so their row IDs match what the links reference.
        id_to_label = {a["id"]: a["label"] for a in self.scan_available_firing_actions()}
        
        link_index = 0
        while f"self.link_selections_{link_index}" in dict_list:
            self.add_new_link_row()  # creates row, appends [] to self.link_selections
        
            raw_val = dict_list[f"self.link_selections_{link_index}"]
            selections = raw_val.split("||") if raw_val else []
            self.link_selections[link_index] = selections
        
            if selections:
                display_labels = [id_to_label.get(sid, sid) for sid in selections]
                self.link_entry_vars[link_index].set(", ".join(display_labels))
            else:
                self.link_entry_vars[link_index].set("Click Here to Create Link")
        
            link_index += 1
        
        bt_index = 0
        while f"self.bt_selections_{bt_index}" in dict_list:
            self.add_new_bt_row()  # creates row, appends [] to self.bt_selections, appends facing StringVar to self.bt_facing
        
            raw_val = dict_list[f"self.bt_selections_{bt_index}"]
            selections = raw_val.split("||") if raw_val else []
            self.bt_selections[bt_index] = selections
        
            if selections:
                display_labels = [id_to_label.get(sid, sid) for sid in selections]
                self.bt_entry_vars[bt_index].set(", ".join(display_labels))
            else:
                self.bt_entry_vars[bt_index].set("Click Here to Create Bumper Trigger")
        
            facing_key = f"self.bt_facing_{bt_index}"
            if facing_key in dict_list:
                self.bt_facing[bt_index].set(dict_list[facing_key])
        
            bt_index += 1

        # Loading Targeting Computers -- must run AFTER links/bumper triggers are restored,
        # otherwise refresh_all_tc_dropdowns() resets a TC assigned to a link to "(none)"
        tc_index = 0
        while f"self.tc_type_{tc_index}" in dict_list:
            self.add_new_tc_row()  # creates row, appends all parallel-list entries with defaults
     
            tc_type_val = dict_list[f"self.tc_type_{tc_index}"]
            self.tc_dropdown_string_vars[tc_index].set(tc_type_val)
            # ^ fires the type dropdown's trace -> recalculates cost/weight/space for this row
     
            qty_key = f"self.tc_qty_{tc_index}"
            if qty_key in dict_list:
                self.tc_qty_string_vars[tc_index].set(dict_list[qty_key])
                # fires trace -> recalculates using the now-correct qty
     
            crew_key = f"self.tc_crew_{tc_index}"
            if crew_key in dict_list:
                self.tc_crew_string_vars[tc_index].set(dict_list[crew_key])
                # no trace on this one -- purely a stored selection, see note in (B)
                # about it resetting to "(none)" if the label doesn't match anything
     
            weapon_key = f"self.tc_weapon_{tc_index}"
            if weapon_key in dict_list:
                self.tc_weapon_string_vars[tc_index].set(dict_list[weapon_key])

            # The type/qty traces are skipped while is_loading, so compute this row's cost/weight/space now
            self.is_loading = False
            self.on_select_targeting_computer_unitied(row_number=tc_index)
            self.is_loading = True
     
            tc_index += 1

        # Once ALL rows across every section have been loaded (weapons, links,
        # crew if/when it's wired in, etc.), call this once so every TC row's
        # dropdown choices reflect what actually got loaded, and any
        # crew/weapon selection that didn't survive the round-trip visibly
        # shows "(none)" rather than silently holding stale text:
        self.refresh_all_tc_dropdowns()            

        ca_index = 0
        while f"self.ca_type_{ca_index}" in dict_list:
            self.add_new_ca_row()  # creates row, appends all parallel-list entries with defaults

            ca_type_val = dict_list[f"self.ca_type_{ca_index}"]
            self.ca_dropdown_string_vars[ca_index].set(ca_type_val)
            # ^ this fires the dropdown's trace, which looks up per-unit cost/weight
            #   for this type and recalculates — safe even though spaces/count aren't
            #   set yet, since it'll just compute a zero-cost row at this point

            facing_key = f"self.ca_facing_{ca_index}"
            if facing_key in dict_list:
                self.ca_facing_string_vars[ca_index].set(dict_list[facing_key])
                # no trace on facing — purely cosmetic, no recalculation needed

            spaces_key = f"self.ca_spaces_qty_{ca_index}"
            if spaces_key in dict_list:
                self.ca_spaces_qty_string_vars[ca_index].set(dict_list[spaces_key])
                # fires trace -> recalculates using current (still-zero) count qty

            count_key = f"self.ca_count_qty_{ca_index}"
            if count_key in dict_list:
                self.ca_count_qty_string_vars[ca_index].set(dict_list[count_key])
                # fires trace -> final recalculation, now with both spaces and count
                # correctly in place, so this is the pass that produces the right totals

            ca_index += 1
        
        rb_index = 0
        while f"self.rb_pounds_qty_{rb_index}" in dict_list:
            self.add_new_rb_row()  # creates row, appends all parallel-list entries with defaults
        
            pounds_key = f"self.rb_pounds_qty_{rb_index}"
            self.rb_pounds_qty_string_vars[rb_index].set(dict_list[pounds_key])
            # fires trace -> on_select_rocket_booster_pounds_unified -> full recalculation
        
            facing_key = f"self.rb_facing_{rb_index}"
            if facing_key in dict_list:
                self.rb_facing_string_vars[rb_index].set(dict_list[facing_key])
                # no trace on facing — cosmetic only
        
            rb_index += 1
        
        pe_index = 0
        while f"self.pe_selection_{pe_index}" in dict_list:
            self.add_new_pe_row()  # creates row (and header/checkbox, on first call)
        
            selection_key = f"self.pe_selection_{pe_index}"
            self.pe_dropdown_string_vars[pe_index].set(dict_list[selection_key])
            # fires trace -> on_select_pe_unified -> calculate_pe_unified
        
            qty_key = f"self.pe_qty_{pe_index}"
            if qty_key in dict_list:
                self.pe_qty_string_vars[pe_index].set(dict_list[qty_key])
                # fires trace -> calculate_pe_unified again, now with correct qty
        
            pe_index += 1
        
        age_key = "self.var_alternate_grenade_equivalent"
        if age_key in dict_list and hasattr(self, 'var_alternate_grenade_equivalent'):
            self.var_alternate_grenade_equivalent.set(dict_list[age_key])
            self.var_alternate_grenade_equivalent_changed_unified()
            # .set() alone won't fire the Checkbutton's command= callback, so we call it explicitly
            # to re-run weight calculations for every row under the restored Alt GE setting

        # 2. DEACTIVATE PROTECTION FLAG
        
        self.is_loading = False

        self.var_six_wheel_chassis.set(                   dict_list['self.var_six_wheel_chassis'])
        self.var_sloped_armor.set(                        dict_list['self.var_sloped_armor'])
        self.var_outer_front_armor_allocation_qty.set(    dict_list['self.var_outer_front_armor_allocation_qty'])
        self.var_outer_back_armor_allocation_qty.set(     dict_list['self.var_outer_back_armor_allocation_qty'])
        self.var_outer_left_armor_allocation_qty.set(     dict_list['self.var_outer_left_armor_allocation_qty'])
        self.var_outer_right_armor_allocation_qty.set(    dict_list['self.var_outer_right_armor_allocation_qty'])
        self.var_outer_top_armor_allocation_qty.set(      dict_list['self.var_outer_top_armor_allocation_qty'])
        self.var_outer_underbody_armor_allocation_qty.set(dict_list['self.var_outer_underbody_armor_allocation_qty'])
        self.var_inner_front_armor_allocation_qty.set(    dict_list['self.var_inner_front_armor_allocation_qty'])
        self.var_inner_back_armor_allocation_qty.set(     dict_list['self.var_inner_back_armor_allocation_qty'])
        self.var_inner_left_armor_allocation_qty.set(     dict_list['self.var_inner_left_armor_allocation_qty'])
        self.var_inner_right_armor_allocation_qty.set(    dict_list['self.var_inner_right_armor_allocation_qty'])
        self.var_inner_top_armor_allocation_qty.set(      dict_list['self.var_inner_top_armor_allocation_qty'])
        self.var_inner_underbody_armor_allocation_qty.set(dict_list['self.var_inner_underbody_armor_allocation_qty'])
        
        self.is_init = False
        self.is_loading = False

        # Ramplate, wheelguards, etc. are priced from armor allocations, which load last -- reprice them now
        self.accessories_special_processing()
        
        # Run a synchronous screen refresh pass
        self.root.update_idletasks()
        self.recalculate()

    def save_record(self, path: str):
        file_output_list = []
        entry_dict: dict = {}
        entry_dict["total_cost"]                                    = self.label_total_cost.cget("text") #This value needs to be saved to identify uploaded files to the webserver
        entry_dict["total_weight"]                                  = self.label_total_weight.cget("text") #This one, too.
        entry_dict["top_speed"]                                     = self.label_top_speed.cget("text")
        entry_dict["accel"]                                         = self.label_accel.cget("text")
        entry_dict["max_accel"]                                     = self.label_max_accel.cget("text")
        entry_dict["hc"]                                            = self.label_hc.cget("text")
        entry_dict["max_hc"]                                        = self.label_max_hc.cget("text")
        entry_dict["front_tire_dp"]                                 = self.label_front_tire_dp.cget("text")
        entry_dict["rear_tire_dp"]                                  = self.label_rear_tire_dp.cget("text")
        entry_dict["engine_dp"]                                     = self.label_engine_dp.cget("text")
        entry_dict["gas_tank_dp"]                                   = self.label_gas_tank_dp.cget("text")
        entry_dict["self.selected_body"]                            = self.selected_body.get()
        entry_dict["self.selected_modifications"]                   = self.selected_modifications.get()
        entry_dict["self.selected_chassis"]                         = self.selected_chassis.get()
        entry_dict["self.selected_suspension"]                      = self.selected_suspension.get()
        entry_dict["self.selected_engine"]                          = self.selected_engine.get()
        entry_dict["self.var_engine_gas_super_charger"]             = self.var_engine_gas_super_charger.get()
        entry_dict["self.var_engine_gas_vp_turbo"]                  = self.var_engine_gas_vp_turbo.get()
        entry_dict["self.var_engine_gas_tube_headers"]              = self.var_engine_gas_tube_headers.get()
        entry_dict["self.var_engine_gas_blue_print"]                = self.var_engine_gas_blue_print.get()
        entry_dict["self.var_engine_gas_turbo"]                     = self.var_engine_gas_turbo.get()
        entry_dict["self.var_engine_electric_super_conductors"]     = self.var_engine_electric_super_conductors.get()
        entry_dict["self.var_engine_electric_platnium_catalysts"]   = self.var_engine_electric_platnium_catalysts.get()
        entry_dict["self.var_engine_electric_extra_power_cells"]    = self.var_engine_electric_extra_power_cells.get()
        entry_dict["self.selected_gas_tank"]                        = self.selected_gas_tank.get()
        entry_dict["self.var_gas_gallon_qty"]                       = self.var_gas_gallon_qty.get()
        entry_dict["self.var_front_tire_qty"]                       = self.var_front_tire_qty.get()
        entry_dict["self.var_rear_tire_qty"]                        = self.var_rear_tire_qty.get()
        entry_dict["self.var_outer_armor_qty"]                      = self.var_outer_armor_qty.get()
        entry_dict["self.var_inner_armor_qty"]                      = self.var_inner_armor_qty.get()
        entry_dict["self.var_front_tire_steelbelting"]              = self.var_front_tire_steelbelting.get()
        entry_dict["self.var_front_tire_radial"]                    = self.var_front_tire_radial.get()
        entry_dict["self.var_front_tire_fireproof"]                 = self.var_front_tire_fireproof.get()
        entry_dict["self.var_front_tire_offroad"]                   = self.var_front_tire_offroad.get()
        entry_dict["self.var_front_tire_racing_slick"]              = self.var_front_tire_racing_slick.get()
        entry_dict["self.var_rear_tire_steelbelting"]               = self.var_rear_tire_steelbelting.get()
        entry_dict["self.var_rear_tire_radial"]                     = self.var_rear_tire_radial.get()
        entry_dict["self.var_rear_tire_fireproof"]                  = self.var_rear_tire_fireproof.get()
        entry_dict["self.var_rear_tire_offroad"]                    = self.var_rear_tire_offroad.get()
        entry_dict["self.var_rear_tire_racing_slick"]               = self.var_rear_tire_racing_slick.get()
        entry_dict["self.selected_front_tire"]                      = self.selected_front_tire.get()
        entry_dict["self.selected_rear_tire"]                       = self.selected_rear_tire.get()
        entry_dict["self.selected_outer_armor"]                     = self.selected_outer_armor.get()
        entry_dict["self.selected_inner_armor"]                     = self.selected_inner_armor.get()

        # Save Crew Section
        loop_max = len(self.crew_dropdown_string_vars)
        for loop_index in range(0, loop_max):
            entry_dict[f"self.crew_title_{loop_index}"] = self.crew_dropdown_string_vars[loop_index].get()
            entry_dict[f"self.crew_skill_driver_{loop_index}"] = self.crew_driver_skill_string_vars[loop_index].get()
            entry_dict[f"self.crew_skill_gunner_{loop_index}"] = self.crew_gunner_skill_string_vars[loop_index].get()
            entry_dict[f"self.crew_skill_handgunner_{loop_index}"] = self.crew_handgunner_skill_string_vars[loop_index].get()

        loop_max = len(self.weapon_dropdown_string_vars)
        for loop_index in range(0,loop_max):
            
            # Get the category type to obtain the sub weapon data dictionary, from there once we know the selected weapon, get the weapon stats
            try: category_name = self.weapon_dropdown_string_vars[loop_index].get() 
            except (IndexError, ValueError, tk.TclError): return #This is a systemic failure

            try: selected_weapon = self.sub_weapon_dropdown_string_vars[loop_index].get()
            except (IndexError, ValueError, tk.TclError): selected_weapon = ""

            weapon_sub_list = self.get_weapon_sub_list(category=category_name)

            # 2. Grab current quantities from the tracking string variables
            try: qty = self.to_int(self.weapon_qty_string_vars[loop_index].get())
            except (IndexError, ValueError, tk.TclError): qty = 0
    
            try: ammo_qty = self.to_int(self.weapon_ammo_qty_string_vars[loop_index].get())
            except (IndexError, ValueError, tk.TclError): ammo_qty = 0
    
            try: extra_mags = self.to_int(self.weapon_extra_mag_qty_string_vars[loop_index].get())
            except (IndexError, ValueError, tk.TclError): extra_mags = 0

            try: facing = self.weapon_mount_dropdown_string_vars[loop_index].get()
            except (IndexError, ValueError, tk.TclError): facing = ""
    
            # 3. FETCH WEAPON BASE STATS FROM YOUR DATABASE
            # (Replace 'self.get_weapon_base_stats' with your actual dictionary/database lookup function)

            weapon_stats = next((entry for entry in weapon_sub_list if entry["Drop-Down Name"] == selected_weapon), None)

            if not weapon_stats:
                # Fallback to zero if the item name isn't found
                weapon_stats = {"base_cost": 0, "base_weight": 0, "base_space": 0.0, "ammo_cost_per": 0, "ammo_weight_per": 0,
                                "DP": "", "To-Hit": "", "Dam": ""}  # read just below -- without these, saving a row with no weapon chosen crashed
    
            dp_str = weapon_stats["DP"]
            to_hit_str = weapon_stats["To-Hit"]
            damage_str = weapon_stats["Dam"]

            entry_dict[f"self.selected_weapon_alt_{loop_index}"]           = category_name
            entry_dict[f'self.selected_sub_weapon_{loop_index}_canvas']    = selected_weapon
            entry_dict[f'self.var_sub_weapon_{loop_index}_qty']            = qty 
            entry_dict[f'self.var_sub_weapon_ammo_{loop_index}_qty']       = ammo_qty
            entry_dict[f'self.var_sub_weapon_extra_mags_{loop_index}_qty'] = extra_mags
            entry_dict[f'self.weapon_armor_facing_{loop_index}']           = facing
            entry_dict[f'self.label_sub_weapon_{loop_index}_tohit']        = to_hit_str
            entry_dict[f'self.label_sub_weapon_{loop_index}_damage']       = damage_str
            entry_dict[f'self.label_hidden_sub_weapon_{loop_index}_dp']    = dp_str

        # Save Targeting Computer Section
        loop_max = len(self.tc_dropdown_string_vars)
        for loop_index in range(0, loop_max):
            entry_dict[f"self.tc_type_{loop_index}"] = self.tc_dropdown_string_vars[loop_index].get()
            entry_dict[f"self.tc_qty_{loop_index}"] = self.tc_qty_string_vars[loop_index].get()
            entry_dict[f"self.tc_crew_{loop_index}"] = self.tc_crew_string_vars[loop_index].get()
            entry_dict[f"self.tc_weapon_{loop_index}"] = self.tc_weapon_string_vars[loop_index].get()

##################
        loop_max = len(self.accessory_qty_string_vars)
        for loop_index in range(0,loop_max):

            try: selected_accessory = self.accessory_dropdown_string_vars[loop_index].get() 
            except (IndexError, ValueError, tk.TclError): return #This is a systemic failure

            # 2. Grab current quantities from the tracking string variables
            try: qty = self.to_int(self.accessory_qty_string_vars[loop_index].get())
            except (IndexError, ValueError, tk.TclError): qty = 0
    
            try: notes = self.accessory_notes_label_objects[loop_index].cget("text")
            except (IndexError, ValueError, tk.TclError): notes = ""
    
            entry_dict[f"self.selected_accessory_{loop_index}"] = selected_accessory
            entry_dict[f'self.accessory_{loop_index}_qty']      = qty 
            entry_dict[f'self.accessory_notes_{loop_index}']    = notes
            
            # --- LINKS ---
            for i in range(len(self.link_selections)):
                entry_dict[f"self.link_selections_{i}"] = "||".join(self.link_selections[i])
            
                # Also persist human-readable labels (including facing) for each linked id,
                # captured at save time, so the game server can display them without
                # needing to re-derive facing from live row data.
                id_to_label = {a["id"]: a["label"] for a in self.scan_available_firing_actions()}
                labels = [id_to_label.get(mid, mid) for mid in self.link_selections[i]]
                entry_dict[f"self.link_labels_{i}"] = "||".join(labels)

        for i in range(len(self.bt_selections)):
            entry_dict[f"self.bt_selections_{i}"] = "||".join(self.bt_selections[i])
            entry_dict[f"self.bt_facing_{i}"] = self.bt_facing[i].get()

        for i in range(len(self.ca_dropdown_string_vars)):
            entry_dict[f"self.ca_type_{i}"] = self.ca_dropdown_string_vars[i].get()
            entry_dict[f"self.ca_facing_{i}"] = self.ca_facing_string_vars[i].get()
            entry_dict[f"self.ca_spaces_qty_{i}"] = self.ca_spaces_qty_string_vars[i].get()
            entry_dict[f"self.ca_count_qty_{i}"] = self.ca_count_qty_string_vars[i].get()

        for i in range(len(self.rb_pounds_qty_string_vars)):
            entry_dict[f"self.rb_pounds_qty_{i}"] = self.rb_pounds_qty_string_vars[i].get()
            entry_dict[f"self.rb_facing_{i}"] = self.rb_facing_string_vars[i].get()            

        if self.var_alternate_grenade_equivalent is not None:
            entry_dict["self.var_alternate_grenade_equivalent"] = self.var_alternate_grenade_equivalent.get() #CRL
        else:
            entry_dict["self.var_alternate_grenade_equivalent"] = "0"
            
        for i in range(len(self.pe_dropdown_string_vars)):
            entry_dict[f"self.pe_selection_{i}"] = self.pe_dropdown_string_vars[i].get()
            entry_dict[f"self.pe_qty_{i}"] = self.pe_qty_string_vars[i].get()

        # -------------------------------------            
        entry_dict["self.var_six_wheel_chassis"]                    = self.var_six_wheel_chassis.get()
        entry_dict["self.var_sloped_armor"]                         = self.var_sloped_armor.get()
        entry_dict["self.var_outer_front_armor_allocation_qty"]     = self.var_outer_front_armor_allocation_qty.get()
        entry_dict["self.var_outer_back_armor_allocation_qty"]      = self.var_outer_back_armor_allocation_qty.get()
        entry_dict["self.var_outer_left_armor_allocation_qty"]      = self.var_outer_left_armor_allocation_qty.get()
        entry_dict["self.var_outer_right_armor_allocation_qty"]     = self.var_outer_right_armor_allocation_qty.get()
        entry_dict["self.var_outer_top_armor_allocation_qty"]       = self.var_outer_top_armor_allocation_qty.get()
        entry_dict["self.var_outer_underbody_armor_allocation_qty"] = self.var_outer_underbody_armor_allocation_qty.get()
        entry_dict["self.var_inner_front_armor_allocation_qty"]     = self.var_inner_front_armor_allocation_qty.get()
        entry_dict["self.var_inner_back_armor_allocation_qty"]      = self.var_inner_back_armor_allocation_qty.get()
        entry_dict["self.var_inner_left_armor_allocation_qty"]      = self.var_inner_left_armor_allocation_qty.get()
        entry_dict["self.var_inner_right_armor_allocation_qty"]     = self.var_inner_right_armor_allocation_qty.get()
        entry_dict["self.var_inner_top_armor_allocation_qty"]       = self.var_inner_top_armor_allocation_qty.get()
        entry_dict["self.var_inner_underbody_armor_allocation_qty"] = self.var_inner_underbody_armor_allocation_qty.get()
        file_output_list.append(entry_dict)
        with open(self.current_file_path, "w", encoding="UTF-8") as output_file:
            output_file.write(str(file_output_list))

    def add_labels_canvas(self, canvas_type):
        tk.Label(canvas_type, text="Python Car Wars Designer", anchor="w").grid(row = self.grid_row_form_total, column = self.grid_col_item, sticky="w")
        tk.Label(canvas_type, text="Total:", anchor="w").grid(row = self.grid_row_form_total, column = self.grid_col_qty, sticky="w", columnspan=3)
        self.label_total_cost          = tk.Label(canvas_type, text="0", anchor="w")
        self.label_total_cost.grid(row=self.grid_row_form_header, column=self.grid_col_cost, sticky="w")
        self.label_total_weight        = tk.Label(canvas_type, text="0", anchor="w")
        self.label_total_weight.grid(row=self.grid_row_form_header, column=self.grid_col_weight, sticky="w")
        self.label_total_space         = tk.Label(canvas_type, text="0", anchor="w")
        self.label_total_space.grid(row=self.grid_row_form_header, column=self.grid_col_spaces, sticky="w")
        self.label_max_weight          = tk.Label(canvas_type, text="0", anchor="w")
        self.label_max_weight.grid(row=self.grid_row_form_header, column=self.grid_col_max_weight, sticky="w")
        self.label_total_power_factors = tk.Label(canvas_type, text="0", anchor="w")
        self.label_total_power_factors.grid(row=self.grid_row_form_header, column=self.grid_col_power_factors, sticky="w")
        self.label_final_engine_mpg    = tk.Label(canvas_type, text="0", anchor="w")
        self.label_final_engine_mpg.grid(row=self.grid_row_form_header, column=self.grid_col_base_mpg, sticky="w")

        tk.Label(canvas_type, text="Design Validity",                   anchor="w").grid(column=self.grid_col_item,                 row=self.grid_row_red_alert,                 sticky="w")
        tk.Label(canvas_type, text="Item",                              anchor="w").grid(column=self.grid_col_item,                 row=self.grid_row_form_header,               sticky="w")
        tk.Label(canvas_type, text="Qty",                               anchor="w").grid(column=self.grid_col_qty,                  row=self.grid_row_form_header,               sticky="w")
        tk.Label(canvas_type, text="Cost",                              anchor="w").grid(column=self.grid_col_cost,                 row=self.grid_row_form_total,                sticky="w")
        tk.Label(canvas_type, text="Weight",                            anchor="w").grid(column=self.grid_col_weight,               row=self.grid_row_form_total,                sticky="w")
        tk.Label(canvas_type, text="Spaces",                            anchor="w").grid(column=self.grid_col_spaces,               row=self.grid_row_form_total,                sticky="w", columnspan=2)
        tk.Label(canvas_type, text="DP",                                anchor="w").grid(column=self.grid_col_dp,                   row=self.grid_row_form_total,                sticky="w")
        tk.Label(canvas_type, text="Max Weight: ",                      anchor="w").grid(column=self.grid_col_max_weight,           row=self.grid_row_form_total,                sticky="w")
        tk.Label(canvas_type, text="Power Factors",                     anchor="w").grid(column=self.grid_col_power_factors,        row=self.grid_row_form_total,                sticky="w")
        tk.Label(canvas_type, text="Base MPG",                          anchor="w").grid(column=self.grid_col_base_mpg,             row=self.grid_row_form_total,                sticky="w")
        tk.Label(canvas_type, text="Range",                             anchor="w").grid(column=self.grid_col_base_mpg,             row=self.grid_row_body_modification,         sticky="w")
        tk.Label(canvas_type, text="Test Track",                        anchor="w").grid(column=self.grid_col_test_track,           row=self.grid_row_form_total,                sticky="w")
        tk.Label(canvas_type, text="Top Speed",                         anchor="w").grid(column=self.grid_col_test_track,           row=self.grid_row_form_header,               sticky="w")
        tk.Label(canvas_type, text="Acceleration",                      anchor="w").grid(column=self.grid_col_test_track,           row=self.grid_row_body,                      sticky="w")
        tk.Label(canvas_type, text="HC",                                anchor="w").grid(column=self.grid_col_test_track,           row=self.grid_row_body_modification,         sticky="w")
        tk.Label(canvas_type, text="Fully Loaded",                      anchor="w").grid(column=self.grid_col_test_track,           row=self.grid_row_chassis,                   sticky="w")
        tk.Label(canvas_type, text="Top Speed",                         anchor="w").grid(column=self.grid_col_test_track,           row=self.grid_row_suspension,                sticky="w")
        tk.Label(canvas_type, text="Acceleration",                      anchor="w").grid(column=self.grid_col_test_track,           row=self.grid_row_engine,                    sticky="w")
        tk.Label(canvas_type, text="HC",                                anchor="w").grid(column=self.grid_col_test_track,           row=self.grid_row_engine_mods_header,        sticky="w")
        ttk.Separator(canvas_type, orient='horizontal').grid(column=self.grid_col_test_track, row=self.grid_row_form_total, sticky="new", columnspan=2)
        ttk.Separator(canvas_type, orient='horizontal').grid(column=self.grid_col_test_track, row=self.grid_row_chassis, sticky="new", columnspan=2)
        ttk.Separator(canvas_type, orient='horizontal').grid(column=self.grid_col_test_track, row=self.grid_row_gas_engine_mods, sticky="new", columnspan=2)
        ttk.Separator(canvas_type, orient='vertical').grid(column=self.grid_col_test_track, row=self.grid_row_form_total, sticky="nsw", rowspan=8)
        ttk.Separator(canvas_type, orient='vertical').grid(column=self.grid_col_test_track_numbers, row=self.grid_row_form_total, sticky="nse", rowspan=8)
        tk.Label(canvas_type, text="Unassigned:",                       anchor="w").grid(column=self.grid_col_spaces,               row=self.grid_row_armor_header,               sticky="w")
        tk.Label(canvas_type, text="Front:",                            anchor="w").grid(column=self.grid_col_dp,                   row=self.grid_row_armor_header,               sticky="w")
        tk.Label(canvas_type, text="Back:",                             anchor="w").grid(column=self.grid_col_max_weight,           row=self.grid_row_armor_header,               sticky="w")
        tk.Label(canvas_type, text="Left:",                             anchor="w").grid(column=self.grid_col_power_factors,        row=self.grid_row_armor_header,               sticky="w")
        tk.Label(canvas_type, text="Right:",                            anchor="w").grid(column=self.grid_col_base_mpg,             row=self.grid_row_armor_header,               sticky="w")
        tk.Label(canvas_type, text="Top:",                              anchor="w").grid(column=self.grid_col_test_track,           row=self.grid_row_armor_header,               sticky="w")
        tk.Label(canvas_type, text="Underbody:",                        anchor="w").grid(column=self.grid_col_test_track_numbers,   row=self.grid_row_armor_header,               sticky="w")

        self.label_body_selected = tk.Label(canvas_type, text="0", anchor="w")
        self.label_body_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_body_cost.grid(column=self.grid_col_cost, row=self.grid_row_body, sticky="w")
        self.label_body_weight = tk.Label(canvas_type, text="0", anchor="w")
        self.label_body_weight.grid(column=self.grid_col_weight , row=self.grid_row_body, sticky="w")
        self.label_body_spaces = tk.Label(canvas_type, text="0", anchor="w")
        self.label_body_spaces.grid(column=self.grid_col_spaces, row=self.grid_row_body, sticky="w")
        self.label_hidden_cargo_spaces = tk.Label(canvas_type, text="0", anchor="w")

        self.label_body_max_weight = tk.Label(canvas_type, text="0", anchor="w")
        self.hidden_body_cycle = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_body_armor_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_body_armor_weight = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_body_hc = tk.Label(canvas_type, text="0", anchor="w")

        self.label_modificiation_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_modificiation_cost.grid(column=self.grid_col_cost,row=self.grid_row_body_modification, sticky="w")
        self.label_modificiation_weight = tk.Label(canvas_type, text="0", anchor="w")
        self.label_modificiation_weight.grid(column=self.grid_col_weight ,row=self.grid_row_body_modification, sticky="w")
        self.label_modificiation_space = tk.Label(canvas_type, text="0", anchor="w")
        self.label_modificiation_space.grid(column=self.grid_col_spaces,row=self.grid_row_body_modification, sticky="w")
        self.label_hidden_modification_cargo_space = tk.Label(canvas_type, text="0", anchor="w")

        self.var_six_wheel_chassis = tk.StringVar(value="0")
        self.check_six_wheel_chassis = tk.Checkbutton(canvas_type, text="Six Wheel Chassis", variable=self.var_six_wheel_chassis, command=self.var_six_wheel_chassis_changed, anchor="w")
        self.check_six_wheel_chassis.grid(column=self.grid_col_qty,row=self.grid_row_chassis, sticky="w", columnspan=6)

        self.var_sloped_armor = tk.StringVar(value="0")
        self.check_sloped_armor = tk.Checkbutton(canvas_type, text="Sloped Armor", variable=self.var_sloped_armor, command=self.var_sloped_armor_changed, anchor="w")
        self.check_sloped_armor.grid(column=self.grid_col_qty,row=self.grid_row_armor_header, sticky="w", columnspan=6)

        self.label_chassis_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_chassis_cost.grid(column=self.grid_col_cost, row=self.grid_row_chassis, sticky="w")

        self.label_suspension_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_suspension_cost.grid(column=self.grid_col_cost, row=self.grid_row_suspension, sticky="w")

        self.label_engine_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_engine_cost.grid(column=self.grid_col_cost,row=self.grid_row_engine, sticky="w")
        self.label_engine_weight = tk.Label(canvas_type, text="0", anchor="w")
        self.label_engine_weight.grid(column=self.grid_col_weight ,row=self.grid_row_engine, sticky="w")
        self.label_engine_space = tk.Label(canvas_type, text="0", anchor="w")
        self.label_engine_space.grid(column=self.grid_col_spaces,row=self.grid_row_engine, sticky="w")
        self.label_engine_dp = tk.Label(canvas_type, text="0", anchor="w")
        self.label_engine_dp.grid(column=self.grid_col_dp,row=self.grid_row_engine, sticky="w")
        self.label_engine_pf = tk.Label(canvas_type, text="0", anchor="w")
        self.label_engine_pf.grid(column=self.grid_col_power_factors,row=self.grid_row_engine, sticky="w")
        self.label_engine_mpg = tk.Label(canvas_type, text="0", anchor="w")
        self.label_engine_mpg.grid(column=self.grid_col_base_mpg,row=self.grid_row_engine, sticky="w")
        self.label_engine_type = tk.Label(canvas_type, text="0", anchor="w")
        self.label_range = tk.Label(canvas_type, text="0", anchor="w")
        self.label_range.grid(column=self.grid_col_base_mpg, row=self.grid_row_chassis, sticky="w")
        self.label_top_speed = tk.Label(canvas_type, text="0", anchor="w")
        self.label_top_speed.grid(column=self.grid_col_test_track_numbers, row=self.grid_row_form_header, sticky="w")
        self.label_accel = tk.Label(canvas_type, text="0", anchor="w")
        self.label_accel.grid(column=self.grid_col_test_track_numbers, row=self.grid_row_body, sticky="w")
        self.label_hc = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hc.grid(column=self.grid_col_test_track_numbers, row=self.grid_row_body_modification, sticky="w")
        self.label_max_weight_top_speed = tk.Label(canvas_type, text="0", anchor="w")
        self.label_max_weight_top_speed.grid(column=self.grid_col_test_track_numbers, row=self.grid_row_suspension, sticky="w")
        self.label_max_accel = tk.Label(canvas_type, text="0", anchor="w")
        self.label_max_accel.grid(column=self.grid_col_test_track_numbers, row=self.grid_row_engine, sticky="w")
        self.label_max_hc = tk.Label(canvas_type, text="0", anchor="w")
        self.label_max_hc.grid(column=self.grid_col_test_track_numbers, row=self.grid_row_engine_mods_header, sticky="w")

        tk.Label(canvas_type, text="Engine Modifications", anchor="w").grid(column=self.grid_col_item, row=self.grid_row_engine_mods_header, sticky="w") # Place the label in the window

        self.label_gas_header = tk.Label(canvas_type, text="Gas", anchor="w")
        self.label_gas_header.grid(column=self.grid_col_item, row=self.grid_row_gas_engine_mods, sticky="w") # Place the label in the window

        self.var_engine_gas_super_charger = tk.StringVar(value="0")
        self.check_engine_gas_super_charger = tk.Checkbutton(canvas_type, text="Super Charger", variable=self.var_engine_gas_super_charger, command=self.var_engine_gas_super_charger_changed, anchor="w")
        self.check_engine_gas_super_charger.grid(column=self.grid_col_qty,row=self.grid_row_gas_engine_mods, sticky="w", columnspan=6)
        self.check_engine_gas_super_charger.config(state="disabled")

        self.var_engine_gas_vp_turbo = tk.StringVar(value="0")
        self.check_engine_gas_vp_turbo = tk.Checkbutton(canvas_type, text="VP Turbo", variable=self.var_engine_gas_vp_turbo, command=self.var_engine_gas_vp_turbo_changed, anchor="w")
        self.check_engine_gas_vp_turbo.grid(column=self.grid_col_cost,row=self.grid_row_gas_engine_mods, sticky="w", columnspan=6)
        self.check_engine_gas_vp_turbo.config(state="disabled")

        self.var_engine_gas_tube_headers = tk.StringVar(value="0")
        self.check_engine_gas_tube_headers = tk.Checkbutton(canvas_type, text="Tube Headers", variable=self.var_engine_gas_tube_headers, command=self.var_engine_gas_tube_headers_changed, anchor="w")
        self.check_engine_gas_tube_headers.grid(column=self.grid_col_dp,row=self.grid_row_gas_engine_mods, sticky="w", columnspan=3)
        self.check_engine_gas_tube_headers.config(state="disabled")

        self.var_engine_gas_blue_print = tk.StringVar(value="0")
        self.check_engine_gas_blue_print = tk.Checkbutton(canvas_type, text="Blue Print", variable=self.var_engine_gas_blue_print, command=self.var_engine_gas_blue_print_changed, anchor="w")
        self.check_engine_gas_blue_print.grid(column=self.grid_col_power_factors,row=self.grid_row_gas_engine_mods, sticky="w")
        self.check_engine_gas_blue_print.config(state="disabled")

        self.var_engine_gas_turbo = tk.StringVar(value="0")
        self.check_engine_gas_turbo = tk.Checkbutton(canvas_type, text="Turbo", variable=self.var_engine_gas_turbo, command=self.var_engine_gas_turbo_changed, anchor="w")
        self.check_engine_gas_turbo.grid(column=self.grid_col_base_mpg,row=self.grid_row_gas_engine_mods, sticky="w")
        self.check_engine_gas_turbo.config(state="disabled")

        self.label_electric_header = tk.Label(canvas_type, text="Electric")
        self.label_electric_header.grid(column=self.grid_col_item, row=self.grid_row_electric_mods, sticky="w")

        self.var_engine_electric_super_conductors = tk.StringVar(value="0")
        self.check_engine_electric_super_conductors = tk.Checkbutton(canvas_type, text="Super Conductors", variable=self.var_engine_electric_super_conductors, command=self.recalculate, anchor="w")
        self.check_engine_electric_super_conductors.grid(column=self.grid_col_qty,row=self.grid_row_electric_mods, sticky="w", columnspan=6)
        self.check_engine_electric_super_conductors.config(state="disabled")

        self.var_engine_electric_platnium_catalysts = tk.StringVar(value="0")
        self.check_engine_electric_platnium_catalysts = tk.Checkbutton(canvas_type, text="Platnium Catalysts", variable=self.var_engine_electric_platnium_catalysts, command=self.recalculate, anchor="w")
        self.check_engine_electric_platnium_catalysts.grid(column=self.grid_col_cost,row=self.grid_row_electric_mods, sticky="w", columnspan=3)
        self.check_engine_electric_platnium_catalysts.config(state="disabled")

        self.var_engine_electric_extra_power_cells = tk.StringVar(value="0")
        self.check_engine_electric_extra_power_cells = tk.Checkbutton(canvas_type, text="Extra Power Cells", variable=self.var_engine_electric_extra_power_cells, command=self.recalculate, anchor="w")
        self.check_engine_electric_extra_power_cells.grid(column=self.grid_col_max_weight,row=self.grid_row_electric_mods, sticky="w", columnspan=6)
        self.check_engine_electric_extra_power_cells.config(state="disabled")

        self.label_engine_mod_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_engine_mod_cost.grid(column=self.grid_col_cost,row=self.grid_row_engine_mods_header, sticky="w")
        self.label_engine_mod_weight = tk.Label(canvas_type, text="0", anchor="w")
        self.label_engine_mod_weight.grid(column=self.grid_col_weight ,row=self.grid_row_engine_mods_header, sticky="w")
        self.label_engine_mod_space = tk.Label(canvas_type, text="0", anchor="w")
        self.label_engine_mod_space.grid(column=self.grid_col_spaces,row=self.grid_row_engine_mods_header, sticky="w")
        self.label_engine_mod_dp = tk.Label(canvas_type, text="0", anchor="w")
        self.label_engine_mod_dp.grid(column=self.grid_col_dp,row=self.grid_row_engine_mods_header, sticky="w")
        self.label_engine_mod_pf = tk.Label(canvas_type, text="0", anchor="w")
        self.label_engine_mod_pf.grid(column=self.grid_col_power_factors,row=self.grid_row_engine_mods_header, sticky="w")
        self.label_engine_mod_mpg = tk.Label(canvas_type, text="0", anchor="w")
        self.label_engine_mod_mpg.grid(column=self.grid_col_base_mpg,row=self.grid_row_engine_mods_header, sticky="w")

        self.label_hidden_gas_tank_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_gas_tank_weight = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_gas_tank_dp = tk.Label(canvas_type, text="0", anchor="w")
        self.label_gas_tank_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_gas_tank_cost.grid(column=self.grid_col_cost,row=self.grid_row_gas_tank, sticky="w")
        self.label_gas_tank_weight = tk.Label(canvas_type, text="0", anchor="w")
        self.label_gas_tank_weight.grid(column=self.grid_col_weight ,row=self.grid_row_gas_tank, sticky="w")
        self.label_gas_tank_space = tk.Label(canvas_type, text="0", anchor="w")
        self.label_gas_tank_space.grid(column=self.grid_col_spaces,row=self.grid_row_gas_tank, sticky="w")
        self.label_gas_tank_dp = tk.Label(canvas_type, text="0", anchor="w")
        self.label_gas_tank_dp.grid(column=self.grid_col_dp,row=self.grid_row_gas_tank, sticky="w")

        self.var_gas_gallon_qty = tk.StringVar(value="0")
        self.entry_gas_gallon_qty = ttk.Entry(canvas_type, textvariable=self.var_gas_gallon_qty, width=3)
        self.entry_gas_gallon_qty.grid(column=self.grid_col_qty,row=self.grid_row_gas_tank, sticky="w")
        self.var_gas_gallon_qty.trace_add("write", self.on_changed_entry_gas_gallon_qty)
        self.var_front_tire_qty = tk.StringVar(value="0")
        self.entry_front_tire_qty = ttk.Entry(canvas_type, textvariable=self.var_front_tire_qty, width=3)
        self.entry_front_tire_qty.grid(column=self.grid_col_qty,row=self.grid_row_front_tire, sticky="w")
        self.var_front_tire_qty.trace_add("write", self.on_changed_front_tire_qty)
        self.var_rear_tire_qty = tk.StringVar(value="0")
        self.entry_rear_tire_qty = ttk.Entry(canvas_type, textvariable=self.var_rear_tire_qty, width=3)
        self.entry_rear_tire_qty.grid(column=self.grid_col_qty,row=self.grid_row_rear_tire, sticky="w")
        self.var_rear_tire_qty.trace_add("write", self.on_changed_rear_tire_qty)
        self.var_outer_armor_qty = tk.StringVar(value="0")
        self.entry_outer_armor_qty = ttk.Entry(canvas_type, textvariable=self.var_outer_armor_qty, width=3)
        self.entry_outer_armor_qty.grid(column=self.grid_col_qty,row=self.grid_row_outer_armor, sticky="w")
        self.var_outer_armor_qty.trace_add("write", self.on_changed_outer_armor_qty)
        self.var_inner_armor_qty = tk.StringVar(value="0")
        self.entry_inner_armor_qty = ttk.Entry(canvas_type, textvariable=self.var_inner_armor_qty, width=3)
        self.entry_inner_armor_qty.grid(column=self.grid_col_qty,row=self.grid_row_inner_armor, sticky="w")
        self.var_inner_armor_qty.trace_add("write", self.on_changed_inner_armor_qty)

        self.label_hidden_front_tire_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_front_tire_weight = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_front_tire_dp = tk.Label(canvas_type, text="0", anchor="w")
        self.label_front_tire_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_front_tire_cost.grid(column=self.grid_col_cost,row=self.grid_row_front_tire, sticky="w")
        self.label_front_tire_weight = tk.Label(canvas_type, text="0", anchor="w")
        self.label_front_tire_weight.grid(column=self.grid_col_weight ,row=self.grid_row_front_tire, sticky="w")
        self.label_front_tire_dp = tk.Label(canvas_type, text="0", anchor="w")
        self.label_front_tire_dp.grid(column=self.grid_col_dp,row=self.grid_row_front_tire, sticky="w")

        self.var_front_tire_steelbelting = tk.StringVar(value="0")
        self.check_front_tire_steelbelting = tk.Checkbutton(canvas_type, text="Steelbelting", variable=self.var_front_tire_steelbelting, command=self.var_front_tire_steelbelting_changed, anchor="w")
        self.check_front_tire_steelbelting.grid(column=self.grid_col_max_weight,row=self.grid_row_front_tire, sticky="w")

        self.var_front_tire_radial = tk.StringVar(value="0")
        self.check_front_tire_radial = tk.Checkbutton(canvas_type, text="Radial", variable=self.var_front_tire_radial, command=self.var_front_tire_radial_changed, anchor="w")
        self.check_front_tire_radial.grid(column=self.grid_col_power_factors,row=self.grid_row_front_tire, sticky="w")

        self.var_front_tire_fireproof = tk.StringVar(value="0")
        self.check_front_tire_fireproof = tk.Checkbutton(canvas_type, text="Fireproof", variable=self.var_front_tire_fireproof, command=self.var_front_tire_fireproof_changed, anchor="w")
        self.check_front_tire_fireproof.grid(column=self.grid_col_base_mpg,row=self.grid_row_front_tire, sticky="w")

        self.var_front_tire_offroad = tk.StringVar(value="0")
        self.check_front_tire_offroad = tk.Checkbutton(canvas_type, text="OffRoad", variable=self.var_front_tire_offroad, command=self.var_front_tire_offroad_changed, anchor="w")
        self.check_front_tire_offroad.grid(column=self.grid_col_test_track,row=self.grid_row_front_tire, sticky="w")

        self.var_front_tire_racing_slick = tk.StringVar(value="0")
        self.check_front_tire_racing_slick = tk.Checkbutton(canvas_type, text="Racing Slicks", variable=self.var_front_tire_racing_slick, command=self.var_front_tire_racing_slick_changed, anchor="w")
        self.check_front_tire_racing_slick.grid(column=self.grid_col_test_track_numbers,row=self.grid_row_front_tire, sticky="w")

        self.label_hidden_rear_tire_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_rear_tire_weight = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_rear_tire_dp = tk.Label(canvas_type, text="0", anchor="w")
        self.label_rear_tire_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_rear_tire_cost.grid(column=self.grid_col_cost,row=self.grid_row_rear_tire, sticky="w")
        self.label_rear_tire_weight = tk.Label(canvas_type, text="0", anchor="w")
        self.label_rear_tire_weight.grid(column=self.grid_col_weight ,row=self.grid_row_rear_tire, sticky="w")
        self.label_rear_tire_dp = tk.Label(canvas_type, text="0", anchor="w")
        self.label_rear_tire_dp.grid(column=self.grid_col_dp,row=self.grid_row_rear_tire, sticky="w")

        self.var_rear_tire_steelbelting = tk.StringVar(value="0")
        self.check_rear_tire_steelbelting = tk.Checkbutton(canvas_type, text="Steelbelting", variable=self.var_rear_tire_steelbelting, command=self.var_rear_tire_steelbelting_changed, anchor="w")
        self.check_rear_tire_steelbelting.grid(column=self.grid_col_max_weight,row=self.grid_row_rear_tire, sticky="w")

        self.var_rear_tire_radial = tk.StringVar(value="0")
        self.check_rear_tire_radial = tk.Checkbutton(canvas_type, text="Radial", variable=self.var_rear_tire_radial, command=self.var_rear_tire_radial_changed, anchor="w")
        self.check_rear_tire_radial.grid(column=self.grid_col_power_factors,row=self.grid_row_rear_tire, sticky="w")

        self.var_rear_tire_fireproof = tk.StringVar(value="0")
        self.check_rear_tire_fireproof = tk.Checkbutton(canvas_type, text="Fireproof", variable=self.var_rear_tire_fireproof, command=self.var_rear_tire_fireproof_changed, anchor="w")
        self.check_rear_tire_fireproof.grid(column=self.grid_col_base_mpg,row=self.grid_row_rear_tire, sticky="w")

        self.var_rear_tire_offroad = tk.StringVar(value="0")
        self.check_rear_tire_offroad = tk.Checkbutton(canvas_type, text="OffRoad", variable=self.var_rear_tire_offroad, command=self.var_rear_tire_offroad_changed, anchor="w")
        self.check_rear_tire_offroad.grid(column=self.grid_col_test_track,row=self.grid_row_rear_tire, sticky="w")

        self.var_rear_tire_racing_slick = tk.StringVar(value="0")
        self.check_rear_tire_racing_slick = tk.Checkbutton(canvas_type, text="Racing Slicks", variable=self.var_rear_tire_racing_slick, command=self.var_rear_tire_racing_slick_changed, anchor="w")
        self.check_rear_tire_racing_slick.grid(column=self.grid_col_test_track_numbers,row=self.grid_row_rear_tire, sticky="w")

        self.label_armor_header = tk.Label(canvas_type, text="Armor", anchor="w")
        self.label_armor_header.grid(column=self.grid_col_item, row=self.grid_row_armor_header, sticky="w")

        self.label_outer_armor_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_outer_armor_cost.grid(column=self.grid_col_cost,row=self.grid_row_outer_armor, sticky="w")
        self.label_outer_armor_weight = tk.Label(canvas_type, text="0", anchor="w")
        self.label_outer_armor_weight.grid(column=self.grid_col_weight ,row=self.grid_row_outer_armor, sticky="w")
        self.label_inner_armor_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_inner_armor_cost.grid(column=self.grid_col_cost,row=self.grid_row_inner_armor, sticky="w")
        self.label_inner_armor_weight = tk.Label(canvas_type, text="0", anchor="w")
        self.label_inner_armor_weight.grid(column=self.grid_col_weight ,row=self.grid_row_inner_armor, sticky="w")

        self.label_hidden_outer_armor_selection = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_outer_armor_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_outer_armor_weight = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_inner_armor_selection = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_inner_armor_cost = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_inner_armor_weight = tk.Label(canvas_type, text="0", anchor="w")

        self.label_outer_unassigned_armor_qty = tk.Label(canvas_type, text="0", anchor="w")
        self.label_outer_unassigned_armor_qty.grid(column=self.grid_col_spaces,row=self.grid_row_outer_armor, sticky="w")

        self.label_inner_unassigned_armor_qty = tk.Label(canvas_type, text="0", anchor="w")
        self.label_inner_unassigned_armor_qty.grid(column=self.grid_col_spaces,row=self.grid_row_inner_armor, sticky="w")

        self.var_outer_front_armor_allocation_qty = tk.StringVar(value="0")
        self.entry_outer_front_armor_allocation_qty = ttk.Entry(canvas_type, textvariable=self.var_outer_front_armor_allocation_qty, width=3)
        self.entry_outer_front_armor_allocation_qty.grid(column=self.grid_col_dp,row=self.grid_row_outer_armor, sticky="w")
        self.var_outer_front_armor_allocation_qty.trace_add("write", self.on_changed_entry_outer_armor_allocation_qty)

        self.var_outer_back_armor_allocation_qty = tk.StringVar(value="0")
        self.entry_outer_back_armor_allocation_qty = ttk.Entry(canvas_type, textvariable=self.var_outer_back_armor_allocation_qty, width=3)
        self.entry_outer_back_armor_allocation_qty.grid(column=self.grid_col_max_weight,row=self.grid_row_outer_armor, sticky="w")
        self.var_outer_back_armor_allocation_qty.trace_add("write", self.on_changed_entry_outer_armor_allocation_qty)

        self.var_outer_left_armor_allocation_qty = tk.StringVar(value="0")
        self.entry_outer_left_armor_allocation_qty = ttk.Entry(canvas_type, textvariable=self.var_outer_left_armor_allocation_qty, width=3)
        self.entry_outer_left_armor_allocation_qty.grid(column=self.grid_col_power_factors,row=self.grid_row_outer_armor, sticky="w")
        self.var_outer_left_armor_allocation_qty.trace_add("write", self.on_changed_entry_outer_armor_allocation_qty)

        self.var_outer_right_armor_allocation_qty = tk.StringVar(value="0")
        self.entry_outer_right_armor_allocation_qty = ttk.Entry(canvas_type, textvariable=self.var_outer_right_armor_allocation_qty, width=3)
        self.entry_outer_right_armor_allocation_qty.grid(column=self.grid_col_base_mpg,row=self.grid_row_outer_armor, sticky="w")
        self.var_outer_right_armor_allocation_qty.trace_add("write", self.on_changed_entry_outer_armor_allocation_qty)

        self.var_outer_top_armor_allocation_qty = tk.StringVar(value="0")
        self.entry_outer_top_armor_allocation_qty = ttk.Entry(canvas_type, textvariable=self.var_outer_top_armor_allocation_qty, width=3)
        self.entry_outer_top_armor_allocation_qty.grid(column=self.grid_col_test_track,row=self.grid_row_outer_armor, sticky="w")
        self.var_outer_top_armor_allocation_qty.trace_add("write", self.on_changed_entry_outer_armor_allocation_qty)

        self.var_outer_underbody_armor_allocation_qty = tk.StringVar(value="0")
        self.entry_outer_underbody_armor_allocation_qty = ttk.Entry(canvas_type, textvariable=self.var_outer_underbody_armor_allocation_qty, width=3)
        self.entry_outer_underbody_armor_allocation_qty.grid(column=self.grid_col_test_track_numbers,row=self.grid_row_outer_armor, sticky="w")
        self.var_outer_underbody_armor_allocation_qty.trace_add("write", self.on_changed_entry_outer_armor_allocation_qty)

        self.var_inner_front_armor_allocation_qty = tk.StringVar(value="0")
        self.entry_inner_front_armor_allocation_qty = ttk.Entry(canvas_type, textvariable=self.var_inner_front_armor_allocation_qty, width=3)
        self.entry_inner_front_armor_allocation_qty.grid(column=self.grid_col_dp,row=self.grid_row_inner_armor, sticky="w")
        self.var_inner_front_armor_allocation_qty.trace_add("write", self.on_changed_entry_inner_armor_allocation_qty)

        self.var_inner_back_armor_allocation_qty = tk.StringVar(value="0")
        self.entry_inner_back_armor_allocation_qty = ttk.Entry(canvas_type, textvariable=self.var_inner_back_armor_allocation_qty, width=3)
        self.entry_inner_back_armor_allocation_qty.grid(column=self.grid_col_max_weight,row=self.grid_row_inner_armor, sticky="w")
        self.var_inner_back_armor_allocation_qty.trace_add("write", self.on_changed_entry_inner_armor_allocation_qty)

        self.var_inner_left_armor_allocation_qty = tk.StringVar(value="0")
        self.entry_inner_left_armor_allocation_qty = ttk.Entry(canvas_type, textvariable=self.var_inner_left_armor_allocation_qty, width=3)
        self.entry_inner_left_armor_allocation_qty.grid(column=self.grid_col_power_factors,row=self.grid_row_inner_armor, sticky="w")
        self.var_inner_left_armor_allocation_qty.trace_add("write", self.on_changed_entry_inner_armor_allocation_qty)

        self.var_inner_right_armor_allocation_qty = tk.StringVar(value="0")
        self.entry_inner_right_armor_allocation_qty = ttk.Entry(canvas_type, textvariable=self.var_inner_right_armor_allocation_qty, width=3)
        self.entry_inner_right_armor_allocation_qty.grid(column=self.grid_col_base_mpg,row=self.grid_row_inner_armor, sticky="w")
        self.var_inner_right_armor_allocation_qty.trace_add("write", self.on_changed_entry_inner_armor_allocation_qty)

        self.var_inner_top_armor_allocation_qty = tk.StringVar(value="0")
        self.entry_inner_top_armor_allocation_qty = ttk.Entry(canvas_type, textvariable=self.var_inner_top_armor_allocation_qty, width=3)
        self.entry_inner_top_armor_allocation_qty.grid(column=self.grid_col_test_track, row=self.grid_row_inner_armor, sticky="w")
        self.var_inner_top_armor_allocation_qty.trace_add("write", self.on_changed_entry_inner_armor_allocation_qty)

        self.var_inner_underbody_armor_allocation_qty = tk.StringVar(value="0")
        self.entry_inner_underbody_armor_allocation_qty = ttk.Entry(canvas_type, textvariable=self.var_inner_underbody_armor_allocation_qty, width=3)
        self.entry_inner_underbody_armor_allocation_qty.grid(column=self.grid_col_test_track_numbers,row=self.grid_row_inner_armor, sticky="w")
        self.var_inner_underbody_armor_allocation_qty.trace_add("write", self.on_changed_entry_inner_armor_allocation_qty)

        self.label_hidden_front_tire_hc     = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_rear_tire_hc      = tk.Label(canvas_type, text="0", anchor="w")

        self.label_hidden_accessories_hc_1  = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_2  = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_3  = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_4  = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_5  = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_6  = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_7  = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_8  = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_9  = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_10 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_11 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_12 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_13 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_14 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_15 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_16 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_17 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_18 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_19 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_20 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_21 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_22 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_23 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_24 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_25 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_26 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_27 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_28 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_29 = tk.Label(canvas_type, text="0", anchor="w")
        self.label_hidden_accessories_hc_30 = tk.Label(canvas_type, text="0", anchor="w")

        self.label_valid_spaces = tk.Label(canvas_type, text="", anchor="w")
        self.label_valid_spaces.grid(column=self.grid_col_qty, row=self.grid_row_red_alert, sticky="w")
        self.label_valid_weight = tk.Label(canvas_type, text="", anchor="w")
        self.label_valid_weight.grid(column=self.grid_col_cost, row=self.grid_row_red_alert, sticky="w")
        self.label_valid_accessories = tk.Label(canvas_type, text="", anchor="w")
        self.label_valid_accessories.grid(column=self.grid_col_weight, row=self.grid_row_red_alert, sticky="w")
        self.label_valid_ammo_qty = tk.Label(canvas_type, text="", anchor="w")
        self.label_valid_ammo_qty.grid(column=self.grid_col_spaces, row=self.grid_row_red_alert, sticky="w")

    def on_changed_entry_outer_armor_allocation_qty(self, *args):
        try:
            armor_qty:                      int = int(val) if (val := str(self.var_outer_armor_qty.get()).strip()).isdigit() else 0
        except tk.TclError:
            armor_qty = 0
        try:
            front_armor_allocation_qty:     int = int(val) if (val := str(self.var_outer_front_armor_allocation_qty.get()).strip()).isdigit() else 0
        except tk.TclError:
            front_armor_allocation_qty = 0
        try:
            back_armor_allocation_qty:      int = int(val) if (val := str(self.var_outer_back_armor_allocation_qty.get()).strip()).isdigit() else 0
        except tk.TclError:
            back_armor_allocation_qty = 0
        try:
            left_armor_allocation_qty:      int = int(val) if (val := str(self.var_outer_left_armor_allocation_qty.get()).strip()).isdigit() else 0
        except tk.TclError:
            left_armor_allocation_qty = 0
        try:
            right_armor_allocation_qty:     int = int(val) if (val := str(self.var_outer_right_armor_allocation_qty.get()).strip()).isdigit() else 0
        except tk.TclError:
            right_armor_allocation_qty = 0
        try:
            top_armor_allocation_qty:       int = int(val) if (val := str(self.var_outer_top_armor_allocation_qty.get()).strip()).isdigit() else 0
        except tk.TclError:
            top_armor_allocation_qty = 0
        try:
            underbody_armor_allocation_qty: int = int(val) if (val := str(self.var_outer_underbody_armor_allocation_qty.get()).strip()).isdigit() else 0
        except tk.TclError:
            underbody_armor_allocation_qty = 0
        try:
            unassigned_armor_qty:           int = armor_qty - front_armor_allocation_qty - back_armor_allocation_qty - left_armor_allocation_qty - right_armor_allocation_qty - top_armor_allocation_qty - underbody_armor_allocation_qty
        except tk.TclError:
            unassigned_armor_qty = 0
        self.label_outer_unassigned_armor_qty.configure(text=str(unassigned_armor_qty))

    def on_changed_entry_inner_armor_allocation_qty(self, *args):
        try:
            armor_qty:                      int = int(val) if (val := str(self.var_inner_armor_qty.get())).strip().isdigit() else 0
        except tk.TclError:
            armor_qty = 0
        try:
            front_armor_allocation_qty:     int = int(val) if (val := str(self.var_inner_front_armor_allocation_qty.get())).strip().isdigit() else 0
        except tk.TclError:
            front_armor_allocation_qty = 0
        try:
            back_armor_allocation_qty:      int = int(val) if (val := str(self.var_inner_back_armor_allocation_qty.get())).strip().isdigit() else 0
        except tk.TclError:
            back_armor_allocation_qty = 0
        try:
            left_armor_allocation_qty:      int = int(val) if (val := str(self.var_inner_left_armor_allocation_qty.get())).strip().isdigit() else 0
        except tk.TclError:
            left_armor_allocation_qty = 0
        try:
            right_armor_allocation_qty:     int = int(val) if (val := str(self.var_inner_right_armor_allocation_qty.get())).strip().isdigit() else 0
        except tk.TclError:
            right_armor_allocation_qty = 0
        try:
            top_armor_allocation_qty:       int = int(val) if (val := str(self.var_inner_top_armor_allocation_qty.get())).strip().isdigit() else 0
        except tk.TclError:
            top_armor_allocation_qty = 0
        try:
            underbody_armor_allocation_qty: int = int(val) if (val := str(self.var_inner_underbody_armor_allocation_qty.get())).strip().isdigit() else 0
        except tk.TclError:
            underbody_armor_allocation_qty = 0
        try:
            unassigned_armor_qty:           int = armor_qty - front_armor_allocation_qty - back_armor_allocation_qty - left_armor_allocation_qty - right_armor_allocation_qty - top_armor_allocation_qty - underbody_armor_allocation_qty
        except tk.TclError:
            unassigned_armor_qty = 0
        self.label_inner_unassigned_armor_qty.configure(text=str(unassigned_armor_qty))

    def add_buttons_canvas(self, canvas_type):
        """ Add buttons for the user to select up and down values"""
        up_arrow = "\u2191"
        down_arrow = "\u2193"
        self.button_gas_qty_up = tk.Button(canvas_type, text=up_arrow, command=self.on_button_gas_qty_up)
        self.button_gas_qty_up.grid(column=self.grid_left_up_button,row=self.grid_row_gas_tank, sticky="w")
        self.button_gas_qty_down = tk.Button(canvas_type, text=down_arrow, command=self.on_button_gas_qty_down)
        self.button_gas_qty_down.grid(column=self.grid_left_down_button,row=self.grid_row_gas_tank, sticky="w")
        self.button_front_tire_qty_up = tk.Button(canvas_type, text=up_arrow, command=self.on_button_front_tire_qty_up)
        self.button_front_tire_qty_up.grid(column=self.grid_left_up_button,row=self.grid_row_front_tire, sticky="w")
        self.button_front_tire_qty_down = tk.Button(canvas_type, text=down_arrow, command=self.on_button_front_tire_qty_down)
        self.button_front_tire_qty_down.grid(column=self.grid_left_down_button,row=self.grid_row_front_tire, sticky="w")
        self.button_rear_tire_qty_up = tk.Button(canvas_type, text=up_arrow, command=self.on_button_rear_tire_qty_up)
        self.button_rear_tire_qty_up.grid(column=self.grid_left_up_button,row=self.grid_row_rear_tire, sticky="w")
        self.button_rear_tire_qty_down = tk.Button(canvas_type, text=down_arrow, command=self.on_button_rear_tire_qty_down)
        self.button_rear_tire_qty_down.grid(column=self.grid_left_down_button,row=self.grid_row_rear_tire, sticky="w")

        self.button_outer_armor_qty_up = tk.Button(canvas_type, text=up_arrow, command=self.on_button_outer_armor_qty_up)
        self.button_outer_armor_qty_up.grid(column=self.grid_left_up_button,row=self.grid_row_outer_armor, sticky="w")
        self.button_outer_armor_qty_down = tk.Button(canvas_type, text=down_arrow, command=self.on_button_outer_armor_qty_down)
        self.button_outer_armor_qty_down.grid(column=self.grid_left_down_button,row=self.grid_row_outer_armor, sticky="w")
        self.button_inner_armor_qty_up = tk.Button(canvas_type, text=up_arrow, command=self.on_button_inner_armor_qty_up)
        self.button_inner_armor_qty_up.grid(column=self.grid_left_up_button,row=self.grid_row_inner_armor, sticky="w")
        self.button_inner_armor_qty_down = tk.Button(canvas_type, text=down_arrow, command=self.on_button_inner_armor_qty_down)
        self.button_inner_armor_qty_down.grid(column=self.grid_left_down_button,row=self.grid_row_inner_armor, sticky="w")

    def set_columns(self):
        self.grid_row_red_alert          = 0
        self.grid_row_form_total         = self.grid_row_red_alert + 1
        self.grid_row_form_header        = self.grid_row_form_total + 1
        self.grid_row_body               = self.grid_row_form_header + 1
        self.grid_row_body_modification  = self.grid_row_body + 1
        self.grid_row_chassis            = self.grid_row_body_modification + 1
        self.grid_row_suspension         = self.grid_row_chassis + 1
        self.grid_row_engine             = self.grid_row_suspension  + 1
        self.grid_row_engine_mods_header = self.grid_row_engine + 1
        self.grid_row_gas_engine_mods    = self.grid_row_engine_mods_header + 1
        self.grid_row_electric_mods      = self.grid_row_gas_engine_mods + 1
        self.grid_row_gas_tank           = self.grid_row_electric_mods + 1
        self.grid_row_front_tire         = self.grid_row_gas_tank + 1
        self.grid_row_rear_tire          = self.grid_row_front_tire + 1
        self.grid_row_crew_header        = self.grid_row_rear_tire + 1
        self.grid_row_armor_header       = self.grid_row_crew_header + 1
        self.grid_row_outer_armor        = self.grid_row_armor_header + 1
        self.grid_row_inner_armor        = self.grid_row_outer_armor + 1
        self.grid_row_weapon_alt_1       = self.grid_row_inner_armor + 1
        self.grid_row_sub_weapon_alt_1   = self.grid_row_weapon_alt_1 + 1
        self.grid_col_item                 = 0
        self.grid_col_qty                  = self.grid_col_item + 1
        self.grid_left_up_button           = self.grid_col_qty + 1
        self.grid_left_down_button         = self.grid_left_up_button + 1
        self.grid_right_qty                = self.grid_left_down_button + 1
        self.grid_right_up_button          = self.grid_right_qty + 1
        self.grid_right_down_button        = self.grid_right_up_button + 1
        self.grid_col_weapon_ammo_entry    = self.grid_right_down_button + 1
        self.grid_col_weapon_ammo_qty_up   = self.grid_col_weapon_ammo_entry + 1
        self.grid_col_weapon_ammo_qty_down = self.grid_col_weapon_ammo_qty_up + 1
        self.grid_col_extra_mag_entry      = self.grid_col_weapon_ammo_qty_down + 1
        self.grid_col_extra_mag_qty_up     = self.grid_col_extra_mag_entry + 1
        self.grid_col_extra_mag_qty_down   = self.grid_col_extra_mag_qty_up + 1
        self.grid_col_cost                 = self.grid_col_extra_mag_qty_down + 1
        self.grid_col_weight               = self.grid_col_cost + 1
        self.grid_col_spaces               = self.grid_col_weight + 1
        self.grid_col_dp                   = self.grid_col_spaces + 1
        self.grid_col_max_weight           = self.grid_col_dp + 1
        self.grid_col_power_factors        = self.grid_col_max_weight + 1
        self.grid_col_base_mpg             = self.grid_col_power_factors + 1
        self.grid_col_test_track           = self.grid_col_base_mpg + 1
        self.grid_col_test_track_numbers   = self.grid_col_test_track + 1
        self.grid_col_last_column          = self.grid_col_test_track_numbers + 1
        self.crew_row                      = 114
        self.weapon_row                    = self.crew_row + 2
        self.targeting_computer_row        = self.weapon_row + 2
        self.accessory_row                 = self.targeting_computer_row + 2
        self.links_row                     = self.accessory_row + 2
        self.bumper_trigger_row            = self.links_row + 2
        self.component_armor_row           = self.bumper_trigger_row + 2
        self.rocket_booster_row            = self.component_armor_row + 2
        self.pe_row                        = self.rocket_booster_row + 2

    def add_dropdowns_canvas(self, canvas_type):
        self.get_body_dictionaries()
        self.get_modifications_dictionaries()
        self.get_chassis_dictionaries()
        self.get_suspension_dictionaries()
        self.get_engines_dictionaries()
        self.get_gas_tank_dictionaries()
        self.get_tires_dictionaries()
        self.get_weapon_dictionaries_alt()
        self.get_accessories_dictionaries()
        self.get_targeting_computers_dictionaries()
        self.get_outer_armor_dictionaries()
        self.get_inner_armor_dictionaries()
        self.get_personal_equipment_dictionaries()
        self.add_dropdown_body_canvas(canvas_type=canvas_type)
        self.add_dropdown_modifications_canvas(canvas_type=canvas_type)
        self.add_dropdown_chassis_canvas(canvas_type=canvas_type)
        self.add_dropdown_suspension_canvas(canvas_type=canvas_type)
        self.add_dropdown_engines_canvas(canvas_type=canvas_type)
        self.add_dropdown_gas_tank_canvas(canvas_type=canvas_type)
        self.add_dropdown_front_tires_canvas(canvas_type=canvas_type)
        self.add_dropdown_rear_tires_canvas(canvas_type=canvas_type)
        self.add_dropdown_outer_armor_canvas(canvas_type=canvas_type)
        self.add_dropdown_inner_armor_canvas(canvas_type=canvas_type)

    def add_dropdown_body_canvas(self, canvas_type):
        self.selected_body = tk.StringVar()
        self.selected_body.set("Body") # Set default option

        # Options for the dropdown
        #options = ["Body", "Body", "Light Cycle", "Medium Cycle", "Heavy Cycle", "Light SideCar",
        options = ["Body", "Light Cycle", "Medium Cycle", "Heavy Cycle", "Light SideCar",
                   "Heavy SideCar", "Light Trike", "Medium Trike", "Heavy Trike",
                    "x-Hvy Trike", "Rev. Light Trike", "Rev. Medium Trike", "Rev. Heavy Trike",
                    "Rev. X-Hvy Trike", "Subcompact", "Compact", "Mid-Sized",
                    "Sedan", "Luxury", "Station Wagon", "Pickup",
                    "Pickup, 1 Spc Ext. Cab", "Pickup, 2 Spc Ext. Cab", "Camper", "Van",
                    "Formula One/Indy", "Can-Am", "Sprint", "Funny Car", "Dragster"]
        # Create the dropdown widget
        self.body_dropdown = ttk.OptionMenu(canvas_type, self.selected_body, "Body", *options)
        self.body_dropdown.grid(column=self.grid_col_item, row=self.grid_row_body, sticky="w")
        self.selected_body.trace_add("write", self.on_select_body)

    def add_dropdown_modifications_canvas(self, canvas_type):
        self.selected_modifications = tk.StringVar()
        self.selected_modifications.set("Modifications") # Set default option
        # Options for the dropdown
        options = ["No Mods"
                   , "CA Frame"
                   , "Streamlined"
                   , "CA/Streamlined"]
        # Create the dropdown widget
        self.modification_dropdown = ttk.OptionMenu(canvas_type, self.selected_modifications, "Modifications", *options)
        self.modification_dropdown.grid(column=self.grid_col_item, row=self.grid_row_body_modification, sticky="w")
        self.selected_modifications.trace_add("write", self.on_select_modification)

    def add_dropdown_chassis_canvas(self, canvas_type):
        self.selected_chassis = tk.StringVar()
        self.selected_chassis.set("Chassis")
        # Options for the dropdown
        options = ["Chassis"
                   , "Cycle Chassis"
                   , "Light Chassis"
                   , "Standard Chassis"
                   , "Heavy Chassis"
                   , "Ext Heavy Chassis"]
        # Create the dropdown widget
        self.chassis_dropdown = ttk.OptionMenu(canvas_type, self.selected_chassis, "Chassis", *options)
        self.chassis_dropdown.grid(column=self.grid_col_item, row=self.grid_row_chassis, sticky="w")
        self.selected_chassis.trace_add("write", self.on_select_chassis)

    def add_dropdown_suspension_canvas(self, canvas_type):
        self.selected_suspension = tk.StringVar()
        self.selected_suspension.set("Suspension")
        options = ["Suspension", "Cycle Light Suspension", "Cycle Improved Suspension", "Cycle - Heavy Suspension", "Cycle - OR Suspension", "Light Suspension", "Improved Suspension", "Heavy Suspension", "Off-Road Suspension", "Racing Suspension"]
          # Create the dropdown widget
        self.suspension_dropdown = ttk.OptionMenu(canvas_type, self.selected_suspension, "Suspension", *options)
        self.suspension_dropdown.grid(column=self.grid_col_item, row=self.grid_row_suspension, sticky="w")
        self.selected_suspension.trace_add("write", self.on_select_suspension)

    def add_dropdown_engines_canvas(self, canvas_type):
        self.selected_engine = tk.StringVar()
        self.selected_engine.set("Engine")
        options = ["Engine", "10 cid IC Engine", "30 cid IC Engine",  "50 cid IC Engine",  "100 cid IC Engine",
                   "150 cid IC Engine",  "200 cid IC Engine",  "250 cid IC Engine",  "300 cid IC Engine",
                   "350 cid IC Engine",  "400 cid IC Engine",  "450 cid IC Engine",  "500 cid IC Engine",
                   "700 cid IC Engine", "Small Cycle Power Plant", "Medium Cycle Power Plant", "Large Cycle Power Plant",
                   "Super Cycle Power Plant", "Super Trike Power Plant", "Small Electric Power Plant",
                   "Medium Electric Power Plant", "Large Electric Power Plant", "Super Power Plant",
                   "Sport Power Plant", "ThunderCat Power Plant"]
          # Create the dropdown widget
        self.engine_dropdown = ttk.OptionMenu(canvas_type, self.selected_engine, "Engine", *options)
        self.engine_dropdown.grid(column=self.grid_col_item, row=self.grid_row_engine, sticky="w")
        self.selected_engine.trace_add("write", self.on_select_engines)

    def add_dropdown_gas_tank_canvas(self, canvas_type):
        self.selected_gas_tank = tk.StringVar()
        self.selected_gas_tank.set("Gas Tank")
        options = ["Gas Tank"
                   , "Gas Tank"
                   , "Electric"
                   , "Economy Gas Tank"
                   , "Hvy-Duty Gas Tank"
                   , "Racing Gas Tank"
                   , "Duelling Gas Tank"]
        # Create the dropdown widget
        self.gas_tank_dropdown = ttk.OptionMenu(canvas_type, self.selected_gas_tank, "Gas Tank", *options)
        self.gas_tank_dropdown.grid(column=self.grid_col_item, row=self.grid_row_gas_tank, sticky="w")
        self.selected_gas_tank.trace_add("write", self.on_select_gas_tank)

    def add_dropdown_front_tires_canvas(self, canvas_type):
        self.selected_front_tire = tk.StringVar()
        self.selected_front_tire.set("Tires")
        options = ["Tires"
                   , "Standard Tires"
                   , "Heavy Duty Tires"
                   , "PR Tires"
                   , "Solid Tires"
                   , "Plasticore Tires"]
        # Create the dropdown widget
        self.front_tires_dropdown = ttk.OptionMenu(canvas_type, self.selected_front_tire, "Tires", *options)
        self.front_tires_dropdown.grid(column=self.grid_col_item, row=self.grid_row_front_tire, sticky="w")
        self.selected_front_tire.trace_add("write", self.on_select_front_tires)

    def add_dropdown_rear_tires_canvas(self, canvas_type):
        self.selected_rear_tire = tk.StringVar()
        self.selected_rear_tire.set("Tires")
        options = ["Tires"
                   , "Standard Tires"
                   , "Heavy Duty Tires"
                   , "PR Tires"
                   , "Solid Tires"
                   , "Plasticore Tires"]
        # Create the dropdown widget
        self.rear_tires_dropdown = ttk.OptionMenu(canvas_type, self.selected_rear_tire, "Tires", *options)
        self.rear_tires_dropdown.grid(column=self.grid_col_item, row=self.grid_row_rear_tire, sticky="w")
        self.selected_rear_tire.trace_add("write", self.on_select_rear_tires)

    def add_dropdown_outer_armor_canvas(self, canvas_type):
        self.selected_outer_armor = tk.StringVar()
        self.selected_outer_armor.set("Outer Armor")
        options = self.get_outer_armor_options()
        # Create the dropdown widget
        self.outer_armor_dropdown = ttk.OptionMenu(canvas_type, self.selected_outer_armor, "Outer Armor", *options) #filled elsewhere
        self.outer_armor_dropdown.grid(column=self.grid_col_item, row=self.grid_row_outer_armor, sticky="w")
        self.selected_outer_armor.trace_add("write", self.on_select_outer_armor)

    def add_dropdown_inner_armor_canvas(self, canvas_type):
        self.selected_inner_armor = tk.StringVar()
        self.selected_inner_armor.set("Inner Armor")
        options = self.get_inner_armor_options()
        # Create the dropdown widget
        self.inner_armor_dropdown = ttk.OptionMenu(canvas_type, self.selected_inner_armor, "Inner Armor", *options) #filled elsewhere
        self.inner_armor_dropdown.grid(column=self.grid_col_item, row=self.grid_row_inner_armor, sticky="w")
        self.selected_inner_armor.trace_add("write", self.on_select_inner_armor)

    def on_select_body(self, *args):
        selected_value = self.selected_body.get()
        for entry in self.body_list: #list of dictionaries
            body_type: str = entry.get("Body")
            if selected_value == body_type: #found what we're looking for
                self.is_cycle = entry.get("Cycle")
                if selected_value in ("Subcompact", "Formula One/Indy"):
                    self.label_hidden_body_hc.configure(text="1")
                else:
                    self.label_hidden_body_hc.configure(text="0")
                self.hc_addition()
                self.label_body_selected.configure(text=body_type)
                self.label_body_cost.configure(text=entry.get("Cost"))
                self.label_body_weight.configure(text=entry.get("Weight"))
                self.label_body_max_weight.configure(text=entry.get("Total Weight"))
                self.label_max_weight.configure(text=str(entry.get("Total Weight")))
                self.label_body_spaces.configure(text=entry.get("Total Spaces"))
                self.label_hidden_cargo_spaces.configure(text=entry.get("Cargo Spaces"))
                self.label_hidden_body_armor_cost.configure(text=entry.get("Armor Cost/Point"))
                self.label_hidden_body_armor_weight.configure(text=entry.get("Armor Weight/Point"))
                self.hidden_body_cycle.configure(text=entry.get("Cycle")) #Use this when calculating tire weight, cycles get half weight
                self.on_select_chassis()
                self.recalculate()
                return #exit now

    def on_select_modification(self, *args):
        selected_value = self.selected_modifications.get()
        for entry in self.modifications_list:
            modification_type: str = entry.get("Modification")
            if selected_value == modification_type: # get the values in the body lines for final adjustment
                body_cost: int = self.label_body_cost.cget("text")
                body_weight: int = self.label_body_weight.cget("text")
                body_spaces: int = self.label_body_spaces.cget("text")
                cargo_spaces: int = self.label_hidden_cargo_spaces.cget("text")
                modification_cost: int = int(float(entry.get("Cost")) * body_cost)
                modification_weight: int = int(float(entry.get("Weight")) * body_weight)
                local_sloped_armor = self.to_int(self.var_sloped_armor.get()) * 0.1
                streamline_spaces: float = float(entry.get("Spaces"))
                total_spaces: float = local_sloped_armor + streamline_spaces
                if total_spaces == 0.2: #both have been selected, adjust
                    total_spaces = 0.15
                modification_spaces: int = math.ceil(total_spaces * body_spaces)
                modification_cargo_spaces: int = math.ceil(total_spaces * cargo_spaces)
                self.label_modificiation_cost.configure(text=str(modification_cost))
                self.label_modificiation_weight.configure(text=str(modification_weight))
                self.label_modificiation_space.configure(text=str(modification_spaces))
                self.label_hidden_modification_cargo_space.configure(text=str(modification_cargo_spaces))
                self.recalculate()
                return #exit now
        #If we're here, there's no modification selected, but check to see if we're sloped.
        #Clear everything a previously selected modification set -- a stale cost, weight or
        #cargo-space reduction would otherwise linger (and shrink the per-facing space limit).
        body_spaces: int = self.to_int(self.label_body_spaces.cget("text"))
        cargo_spaces: int = self.to_int(self.label_hidden_cargo_spaces.cget("text"))
        total_spaces = self.to_int(self.var_sloped_armor.get()) * 0.1
        modification_spaces: int = math.ceil(total_spaces * body_spaces)
        modification_cargo_spaces: int = math.ceil(total_spaces * cargo_spaces)
        self.label_modificiation_cost.configure(text="0")
        self.label_modificiation_weight.configure(text="0")
        self.label_modificiation_space.configure(text=str(modification_spaces))
        self.label_hidden_modification_cargo_space.configure(text=str(modification_cargo_spaces))
        self.recalculate()

    def on_select_chassis(self, *args):
        selected_value = self.selected_chassis.get()
        for entry in self.chassis_list:
            chassis_type: str = entry.get("Chassis")
            if selected_value == chassis_type: # get the values in the body lines for final adjustment
                body_cost: int = int(self.label_body_cost.cget("text"))
                body_max_weight: int = int(self.label_body_max_weight.cget("text"))
                chassis_cost: int = math.ceil(entry.get("Cost") * body_cost)
                chassis_max_weight = int(body_max_weight * float(entry.get("Max Weight")))
                self.label_chassis_cost.configure(text=str(chassis_cost))
                self.label_max_weight.configure(text=str(chassis_max_weight))
                body_selected: str = self.label_body_selected.cget("text")
                if body_selected in ["Pickup", "Pickup, 1 Spc Ext. Cab", "Pickup, 2 Spc Ext. Cab", "Camper", "Van"]:
                    if chassis_type == "Ext Heavy Chassis":
                        self.var_six_wheel_chassis.set(1)
                self.recalculate()
                return #exit now

    def var_six_wheel_chassis_changed(self, *args):
        self.recalculate()

    def var_sloped_armor_changed(self, *args):
        self.on_select_outer_armor()
        self.on_select_inner_armor()
        self.on_select_modification()
        self.recalculate()

    def on_select_suspension(self, *args):
        selected_value = self.selected_suspension.get()
        for entry in self.suspension_list:
            suspension_type: str = entry.get("Suspension")
            if selected_value == suspension_type: # get the values in the body lines for final adjustment
                body_cost: int = self.to_int(self.label_body_cost.cget("text"))
                suspension_cost: int = math.ceil(float(entry.get("Cost")) * body_cost)
                hc_value: int = int(entry.get("HC"))
                self.label_hc.configure(text=str(hc_value))
                self.hc_addition()
                self.label_suspension_cost.configure(text=str(suspension_cost)) # we will want to show the proper HC
                self.recalculate()
                return #exit now

    def on_select_engines(self, *args):
        selected_value = self.selected_engine.get()
        for entry in self.engine_list:
            engine_type: str = entry.get("Engine")
            if selected_value == engine_type: # get the values in the body lines for final adjustment
                self.label_engine_cost.configure(text=entry.get("Cost"))
                self.label_engine_weight.configure(text=entry.get("Weight"))
                self.label_engine_space.configure(text=entry.get("Spaces"))
                self.label_engine_dp.configure(text=entry.get("DP"))
                self.label_engine_pf.configure(text=entry.get("Power Factors"))
                self.label_engine_mpg.configure(text=entry.get("Base MPG"))
                self.label_engine_type.configure(text=entry.get("Type"))
                if self.label_engine_type.cget("text") == "Gas":
                    self.hide_electric_engine_options()
                    self.show_gas_engine_options()
                else:
                    self.show_electric_engine_options()
                    self.hide_gas_engine_options()
                self.recalculate()
                return #exit now

    def var_engine_gas_super_charger_changed(self, *args):
        self.recalculate()

    def var_engine_gas_vp_turbo_changed(self, *args):
        self.var_engine_gas_turbo.set(0) # turn off the Turbo if VP Turbo is selected
        self.recalculate()

    def var_engine_gas_turbo_changed(self, *args):
        self.var_engine_gas_vp_turbo.set(0) # turn off the VP turbo if Turbo is selected
        self.recalculate()

    def var_engine_gas_tube_headers_changed(self, *args):
        self.recalculate()

    def var_engine_gas_blue_print_changed(self, *args):
        self.recalculate()

    def on_select_gas_tank(self, *args):
        selected_value = self.selected_gas_tank.get()
        for entry in self.gas_tank_list:
            gas_tank_type: str = entry.get("Gas Tank")
            if selected_value == gas_tank_type: # get the values in the body lines for final adjustment
                gas_gallon_qty: int = self.to_int(self.entry_gas_gallon_qty.get())
                gas_tank_cost = entry.get("Cost")
                gas_tank_weight = entry.get("Weight")
                gas_tank_dp = entry.get("DP")
                self.label_hidden_gas_tank_cost.configure(text=str(gas_tank_cost))
                self.label_hidden_gas_tank_weight.configure(text=str(gas_tank_weight))
                self.label_hidden_gas_tank_dp.configure(text=str(gas_tank_dp))

                if gas_gallon_qty > 0 and gas_tank_cost > 0:
                    new_gas_tank_cost = (gas_tank_cost + 40) * gas_gallon_qty
                    new_gas_tank_weight = (gas_tank_weight + 5) * gas_gallon_qty

                    self.label_gas_tank_cost.configure(text=str(new_gas_tank_cost))
                    self.label_gas_tank_weight.configure(text=str(new_gas_tank_weight))
                    self.label_gas_tank_dp.configure(text=str(gas_tank_dp))
                    self.recalculate()
                else: #zero out the numbers
                    self.label_gas_tank_cost.configure(text=str(0))
                    self.label_gas_tank_weight.configure(text=str(0))
                    self.label_gas_tank_dp.configure(text=str(0))

                return #exit now

    def on_changed_entry_gas_gallon_qty(self, *args):
        gas_gallon_qty = self.to_int(self.var_gas_gallon_qty.get())
        if gas_gallon_qty > 0:
            gas_tank_cost   = self.to_int(self.label_hidden_gas_tank_cost.cget("text"))
            gas_tank_weight = self.to_int(self.label_hidden_gas_tank_weight.cget("text"))
            gas_tank_dp     = self.to_int(self.label_hidden_gas_tank_dp.cget("text"))
            gas_tank_cost   = (gas_tank_cost + 40) * gas_gallon_qty
            gas_tank_weight = (gas_tank_weight + 5) * gas_gallon_qty
            gas_tank_spaces = math.ceil((gas_gallon_qty - 5) / 15)
            self.label_gas_tank_cost.configure(text=str(gas_tank_cost))
            self.label_gas_tank_weight.configure(text=str(gas_tank_weight))
            self.label_gas_tank_dp.configure(text=str(gas_tank_dp))
            self.label_gas_tank_space.configure(text=str(gas_tank_spaces))
        else:
            self.label_gas_tank_cost.configure(text=str(0))
            self.label_gas_tank_weight.configure(text=str(0))
            self.label_gas_tank_dp.configure(text=str(0))
            self.label_gas_tank_space.configure(text=str(0))
        self.recalculate()

    def on_changed_front_tire_qty(self, *args):
        front_tire_qty = self.to_int(self.var_front_tire_qty.get())
        self.var_front_tire_qty.set(value=front_tire_qty)
        self.front_tire_adjustment()
        self.recalculate()

    def on_changed_rear_tire_qty(self, *args):
        rear_tire_qty = self.to_int(self.var_rear_tire_qty.get())
        self.var_rear_tire_qty.set(value=rear_tire_qty)
        self.rear_tire_adjustment()
        self.recalculate()

    def on_changed_outer_armor_qty(self, *args):
        body_armor_cost:    float = float(self.label_hidden_body_armor_cost.cget("text")) #this could be a decimal
        body_armor_weight:  float = float(self.label_hidden_body_armor_weight.cget("text")) #this could be a decimal
        outer_armor_cost:   float = float(self.label_hidden_outer_armor_cost.cget("text"))
        outer_armor_weight: float = float(self.label_hidden_outer_armor_weight.cget("text"))
        try:
            outer_armor_qty: int = int(val) if (val := str(self.var_outer_armor_qty.get()).strip()).isdigit() else 0
        except tk.TclError:
            outer_armor_qty = 0
        self.var_outer_armor_qty.set(value=outer_armor_qty)
        total_armor_cost = outer_armor_cost * outer_armor_qty * body_armor_cost
        self.label_outer_armor_cost.configure(text=self.float_to_str(total_armor_cost))
        self.label_outer_armor_weight.configure(text=self.float_to_str(outer_armor_weight * outer_armor_qty * body_armor_weight))
        self.on_changed_entry_outer_armor_allocation_qty(None)
        self.recalculate()

    def on_changed_inner_armor_qty(self, *args):
        body_armor_cost:    float = float(self.label_hidden_body_armor_cost.cget("text")) #this could be a decimal
        body_armor_weight:  float = float(self.label_hidden_body_armor_weight.cget("text")) #this could be a decimal
        inner_armor_cost:   float = float(self.label_hidden_inner_armor_cost.cget("text"))
        inner_armor_weight: float = float(self.label_hidden_inner_armor_weight.cget("text"))
        try:
            inner_armor_qty = self.to_int(self.var_inner_armor_qty.get())
        except tk.TclError:
            inner_armor_qty = 0
        self.var_inner_armor_qty.set(value=inner_armor_qty)
        total_armor_cost = inner_armor_cost * inner_armor_qty * body_armor_cost
        printed_armor_cost: str = self.float_to_str(total_armor_cost)
        self.label_inner_armor_cost.configure(text=printed_armor_cost)
        printed_armor_weight: str = self.float_to_str(inner_armor_weight * inner_armor_qty * body_armor_weight)
        self.label_inner_armor_weight.configure(text=self.float_to_str(printed_armor_weight))
        self.on_changed_entry_inner_armor_allocation_qty(None)
        self.recalculate()

    def var_front_tire_steelbelting_changed(self, *args):
        self.on_select_front_tires()

    def var_front_tire_radial_changed(self, *args):
        self.var_front_tire_racing_slick.set(0) #turn off slicks if radials are selected
        self.var_front_tire_offroad.set(0)      #turn off off-road if radials are selected
        self.on_select_front_tires()

    def var_front_tire_fireproof_changed(self, *args):
        self.on_select_front_tires()

    def var_front_tire_offroad_changed(self, *args):
        self.var_front_tire_racing_slick.set(0) #turn off slicks if offroad are selected
        self.var_front_tire_radial.set(0)      #turn off radials if offroad are selected
        self.on_select_front_tires()

    def var_front_tire_racing_slick_changed(self, *args):
        self.var_front_tire_offroad.set(0)      #turn off offroad if racing slicks are selected
        self.var_front_tire_radial.set(0)      #turn off radials if racing slicks are selected
        self.on_select_front_tires()

    def on_select_front_tires(self, *args):
        selected_value = self.selected_front_tire.get()
        for entry in self.tires_list:
            tire_type: str = entry.get("Tires")
            if selected_value == tire_type: # get the values in the body lines for final adjustment
                tire_cost = int(entry.get("Cost"))
                tire_weight = int(entry.get("Weight"))
                tire_dp = int(entry.get("DP"))
                self.label_hidden_front_tire_cost.configure(text=str(tire_cost))
                self.label_hidden_front_tire_weight.configure(text=str(tire_weight))
                self.label_hidden_front_tire_dp.configure(text=str(tire_dp))
                self.front_tire_adjustment()
                self.recalculate()
                return #exit now

    def var_rear_tire_steelbelting_changed(self, *args):
        self.on_select_rear_tires()

    def var_rear_tire_radial_changed(self, *args):
        self.var_rear_tire_racing_slick.set(0) #turn off slicks if radials are selected
        self.var_rear_tire_offroad.set(0)      #turn off off-road if radials are selected
        self.on_select_rear_tires()

    def var_rear_tire_fireproof_changed(self, *args):
        self.on_select_rear_tires()

    def var_rear_tire_offroad_changed(self, *args):
        self.var_rear_tire_racing_slick.set(0) #turn off slicks if offroad are selected
        self.var_rear_tire_radial.set(0)      #turn off radials if offroad are selected
        self.on_select_rear_tires()

    def var_rear_tire_racing_slick_changed(self, *args):
        self.var_rear_tire_offroad.set(0)      #turn off offroad if racing slicks are selected
        self.var_rear_tire_radial.set(0)      #turn off radials if racing slicks are selected
        self.on_select_rear_tires()

    def on_select_rear_tires(self, *args):
        selected_value = self.selected_rear_tire.get()
        for entry in self.tires_list:
            tire_type: str = entry.get("Tires")
            if selected_value == tire_type: # get the values in the body lines for final adjustment
                tire_cost = int(entry.get("Cost"))
                tire_weight = int(entry.get("Weight"))
                tire_dp = int(entry.get("DP"))
                self.label_hidden_rear_tire_cost.configure(text=str(tire_cost))
                self.label_hidden_rear_tire_weight.configure(text=str(tire_weight))
                self.label_hidden_rear_tire_dp.configure(text=str(tire_dp))
                self.rear_tire_adjustment()

                self.recalculate()
                return #exit now

    def on_select_outer_armor(self, *args):
        selected_value = self.selected_outer_armor.get()
        for entry in self.outer_armor_list:
        #  "Weight": "0",   "Abbr": "None"}
            armor_type: str = entry.get("Outer Armor")
            if selected_value == armor_type:
                self.label_hidden_outer_armor_selection.configure(text=armor_type)
                outer_armor_cost = float(entry.get("Cost"))
                sloped_armor_adjustment = self.to_int(self.var_sloped_armor.get())
                outer_armor_cost = outer_armor_cost + outer_armor_cost * sloped_armor_adjustment * 0.1
                outer_armor_weight = float(entry.get("Weight"))
                self.label_hidden_outer_armor_cost.configure(text=str(outer_armor_cost))
                self.label_hidden_outer_armor_weight.configure(text=str(outer_armor_weight))
                body_armor_cost:    float = float(self.label_hidden_body_armor_cost.cget("text")) #this could be a decimal
                body_armor_weight:  float = float(self.label_hidden_body_armor_weight.cget("text")) #this could be a decimal
                outer_armor_qty = self.to_int(self.var_outer_armor_qty.get())
                total_armor_cost = outer_armor_cost * outer_armor_qty * body_armor_cost
                self.label_outer_armor_cost.configure(text=self.float_to_str(total_armor_cost))
                self.label_outer_armor_weight.configure(text=self.float_to_str(outer_armor_weight * outer_armor_qty * body_armor_weight))
                self.recalculate()

    def on_select_inner_armor(self, *args):
        selected_value = self.selected_inner_armor.get()
        for entry in self.inner_armor_list:
        #  "Weight": "0",   "Abbr": "None"}
            armor_type: str = entry.get("Inner Armor")
            if selected_value == armor_type:
                self.label_hidden_inner_armor_selection.configure(text=armor_type)
                inner_armor_cost = float(entry.get("Cost"))
                sloped_armor_adjustment = self.to_int(self.var_sloped_armor.get())
                inner_armor_cost = inner_armor_cost + inner_armor_cost * sloped_armor_adjustment * 0.1
                inner_armor_weight = float(entry.get("Weight"))
                self.label_hidden_inner_armor_cost.configure(text=str(inner_armor_cost))
                self.label_hidden_inner_armor_weight.configure(text=str(inner_armor_weight))
                body_armor_cost:    float = float(self.label_hidden_body_armor_cost.cget("text")) #this could be a decimal
                body_armor_weight:  float = float(self.label_hidden_body_armor_weight.cget("text")) #this could be a decimal
                inner_armor_qty = self.to_int(self.var_inner_armor_qty.get())
                printed_armor_cost: str = self.float_to_str(inner_armor_cost * inner_armor_qty * body_armor_cost)
                self.label_inner_armor_cost.configure(text=printed_armor_cost)
                printed_armor_weight: str = self.float_to_str(inner_armor_weight * inner_armor_qty * body_armor_weight)
                self.label_inner_armor_weight.configure(text=self.float_to_str(printed_armor_weight))
                self.recalculate()

    def recalculate(self):
        """Recalculate all the labels for cost, weight and space.  Expect this to be done each time something changes"""
        if self.is_init is True:
            return #we don't need to run recalculate if were still intializing
        engine_type: str = self.label_engine_type.cget("text")
        if engine_type == "Gas":
            self.check_engine_gas_super_charger.config(state="normal")
            self.check_engine_gas_vp_turbo.config(state="normal")
            self.check_engine_gas_tube_headers.config(state="normal")
            self.check_engine_gas_blue_print.config(state="normal")
            self.check_engine_gas_turbo.config(state="normal")
            self.var_engine_electric_super_conductors.set(0)
            self.var_engine_electric_platnium_catalysts.set(0)
            self.var_engine_electric_extra_power_cells.set(0)
            self.check_engine_electric_super_conductors.config(state="disabled")
            self.check_engine_electric_platnium_catalysts.config(state="disabled")
            self.check_engine_electric_extra_power_cells.config(state="disabled")
        elif engine_type == "Electric": #electric options
            self.var_engine_gas_super_charger.set(0)
            self.check_engine_gas_super_charger.config(state="disabled")

            self.var_engine_gas_vp_turbo.set(0)
            self.check_engine_gas_vp_turbo.config(state="disabled")

            self.var_engine_gas_tube_headers.set(0)
            self.check_engine_gas_tube_headers.config(state="disabled")

            self.var_engine_gas_blue_print.set(0)
            self.check_engine_gas_blue_print.config(state="disabled")

            self.var_engine_gas_turbo.set(0)
            self.check_engine_gas_turbo.config(state="disabled")

            self.check_engine_electric_super_conductors.config(state="normal")
            self.check_engine_electric_platnium_catalysts.config(state="normal")
            self.check_engine_electric_extra_power_cells.config(state="normal")
        else: #turn off everything
            self.var_engine_gas_super_charger.set(0)
            self.check_engine_gas_super_charger.config(state="disabled")

            self.var_engine_gas_vp_turbo.set(0)
            self.check_engine_gas_vp_turbo.config(state="disabled")

            self.var_engine_gas_tube_headers.set(0)
            self.check_engine_gas_tube_headers.config(state="disabled")

            self.var_engine_gas_blue_print.set(0)
            self.check_engine_gas_blue_print.config(state="disabled")

            self.var_engine_gas_turbo.set(0)
            self.check_engine_gas_turbo.config(state="disabled")

            self.var_engine_electric_super_conductors.set(0)
            self.var_engine_electric_platnium_catalysts.set(0)
            self.var_engine_electric_extra_power_cells.set(0)
            self.check_engine_electric_super_conductors.config(state="disabled")
            self.check_engine_electric_platnium_catalysts.config(state="disabled")
            self.check_engine_electric_extra_power_cells.config(state="disabled")
            #########################

        body_cost:              int = self.to_int(self.label_body_cost.cget("text"))
        body_weight:            int = self.to_int(self.label_body_weight.cget("text"))
        body_spaces:            int = self.to_int(self.label_body_spaces.cget("text"))
        modificiation_cost:     int = self.to_int(self.label_modificiation_cost.cget("text"))
        modificiation_weight:   int = self.to_int(self.label_modificiation_weight.cget("text"))
        modificiation_space:    int = self.to_int(self.label_modificiation_space.cget("text"))
        chassis_cost:           int = self.to_int(self.label_chassis_cost.cget("text"))
        six_wheel_chassis_cost: int = self.to_int(self.var_six_wheel_chassis.get()) * 100
        suspension_cost:        int = self.to_int(self.label_suspension_cost.cget("text"))
        engine_cost:            int = self.to_int(self.label_engine_cost.cget("text"))
        engine_weight:          int = self.to_int(self.label_engine_weight.cget("text"))
        engine_space:           int = self.to_int(self.label_engine_space.cget("text"))
        engine_power_factors:   int = self.to_int(self.label_engine_pf.cget("text"))
        engine_mpg:             int = self.to_int(self.label_engine_mpg.cget("text"))

        engine_mod_cost, engine_mod_weight, engine_mod_space, engine_mod_power_factors, engine_mod_mpg, engine_mod_dp, engine_mod_accel = self.engine_mods_recalc()

        self.label_engine_mod_cost.configure(text=str(engine_mod_cost))
        self.label_engine_mod_weight.configure(text=str(engine_mod_weight))
        self.label_engine_mod_space.configure(text=str(engine_mod_space))
        self.label_engine_mod_dp.configure(text=str(engine_mod_dp))
        self.label_engine_mod_pf.configure(text=str(engine_mod_power_factors))
        self.label_engine_mod_mpg.configure(text=str(engine_mod_mpg))

        gas_tank_cost   = self.to_int(self.label_gas_tank_cost.cget("text"))
        gas_tank_weight = self.to_int(self.label_gas_tank_weight.cget("text"))
        gas_tank_space  = self.to_int(self.label_gas_tank_space.cget("text"))

        front_tire_cost   = self.to_int(self.label_front_tire_cost.cget("text"))
        front_tire_weight = self.to_int(self.label_front_tire_weight.cget("text"))
        rear_tire_cost    = self.to_int(self.label_rear_tire_cost.cget("text"))
        rear_tire_weight  = self.to_int(self.label_rear_tire_weight.cget("text"))

        outer_armor_cost:   float = float(self.label_outer_armor_cost.cget("text"))
        outer_armor_weight: float = float(self.label_outer_armor_weight.cget("text"))
        inner_armor_cost:   float = float(self.label_inner_armor_cost.cget("text"))
        inner_armor_weight: float = float(self.label_inner_armor_weight.cget("text"))

        crew_data = []
        loop_max = len(self.crew_weight_label_objects)
        for loop_index in range(0, loop_max):
            crew_weight_str = self.crew_weight_label_objects[loop_index].cget("text")
            crew_space_str = self.crew_spaces_label_objects[loop_index].cget("text")
            crew_data.append({
                "weight": float(crew_weight_str),
                "space":  float(crew_space_str),
            })

        
        # ==========================================
        # ADD THIS INSIDE THE WEAPONS LOOP IN recalculate()
        # ==========================================
        # (Presuming your loop uses 'index' or 'loop_index' to parse tracking rows)
        
        for index in range(len(self.sub_weapon_dropdown_string_vars)):
            # 1. Safely parse user ammo entries and extra magazine selectors
            try:
                user_ammo_qty = int(self.weapon_ammo_qty_string_vars[index].get())
            except (ValueError, IndexError, tk.TclError):
                user_ammo_qty = 0
        
            try:
                user_extra_mags = int(self.weapon_extra_mag_qty_string_vars[index].get())
            except (ValueError, IndexError, tk.TclError):
                user_extra_mags = 0

            try:
                weapon_count = int(self.weapon_qty_string_vars[index].get())
                if weapon_count < 1:  # Safeguard against zero or broken counts
                    weapon_count = 1
            except (ValueError, IndexError, tk.TclError):
                weapon_count = 1                
        
            # 2. Extract weapon definition dictionary using your existing alternative lookup function
            # (Matches your dynamic load_record dictionary mechanics)
            selected_weapon_name = self.sub_weapon_dropdown_string_vars[index].get()
            
            # Presuming you fetch sub lists based on parent category
            category_name = self.weapon_dropdown_string_vars[index].get()
            weapon_sub_list = self.get_weapon_sub_list(category=category_name)
            
            weapon_stats = next((entry for entry in weapon_sub_list if entry.get("Drop-Down Name") == selected_weapon_name), None)
            
            if weapon_stats and 'Shots' in weapon_stats:
                base_shots = self.to_int(weapon_stats['Shots'], default=0)
                
                # Calculate maximum legal capacity matching your rule set
                max_allowed_ammo = base_shots * (weapon_count + user_extra_mags)
                
                # 3. INTERCEPT AND EVALUATE RED FLAG
                if user_ammo_qty > max_allowed_ammo:
                    # Option B: Print structural alert text globally to your primary validity dashboard labels
                    self.label_valid_ammo_qty.configure(
                        text=f"🔴 Row {index + 1}: Selected Ammo ({user_ammo_qty}) exceeds allowed max ({max_allowed_ammo})!", 
                        fg="red"
                    )
                else:
                    self.label_valid_ammo_qty.configure(text="")
                    # Revert UI state if formatting clears
                    if index < len(self.weapon_cost_label_objects):
                        # Put your normal base cost mapping string variable updates here
                        pass 

        # This single loop processes all 10 weapon rows automatically
        weapons_data = []
        
        loop_max = len(self.weapon_cost_label_objects)
        for loop_index in range(0, loop_max):
            weapon_cost_obj = self.weapon_cost_label_objects[loop_index]
            weapon_weight_obj = self.weapon_weight_label_objects[loop_index]
            weapon_space_obj = self.weapon_spaces_label_objects[loop_index]
            weapon_cost_str = weapon_cost_obj.cget("text")
            weapon_weight_str = weapon_weight_obj.cget("text")
            weapon_space_str = weapon_space_obj.cget("text")

            wpn_stats = {
                "cost":        float(weapon_cost_str),
                "weight":      float(weapon_weight_str),
                "space":       float(weapon_space_str),
            } #mag cost and weight is already include in the ammo cost and weight, don't include it here as well
            weapons_data.append(wpn_stats)

        # --- Targeting Computer totals (added) ---
        tc_total_cost, tc_total_weight, tc_total_space = self._tc_totals_for_recalculate()

        accessories_data = []

        loop_max = len(self.accessory_cost_label_objects)
        for loop_index in range(0, loop_max):
            accessory_cost_str = self.accessory_cost_label_objects[loop_index].cget("text")
            accessory_weight_str = self.accessory_weight_label_objects[loop_index].cget("text")
            accessory_space_str = self.accessory_spaces_label_objects[loop_index].cget("text")

            accessory_stats = {
                "cost":   self.to_float(accessory_cost_str),
                "weight": self.to_float(accessory_weight_str),
                "space":  self.to_float(accessory_space_str),
            }
            accessories_data.append(accessory_stats)

        active_links_cost = 0
        for i in range(self.link_rows_count):
            link_cost = self.compute_link_cost(self.link_selections[i])
            active_links_cost += link_cost

        active_bt_cost = 50 * len(self.bt_selections) 
    
        component_armor_data = []
        
        loop_max = len(self.ca_cost_label_objects)
        for loop_index in range(0, loop_max):
            ca_cost_str = self.ca_cost_label_objects[loop_index].cget("text")
            ca_weight_str = self.ca_weight_label_objects[loop_index].cget("text")
            ca_space_str = self.ca_space_label_objects[loop_index].cget("text")
        
            ca_stats = {
                "cost":   self.to_float(ca_cost_str),
                "weight": self.to_float(ca_weight_str),
                "space":  self.to_float(ca_space_str),
            }
            component_armor_data.append(ca_stats)

        # This single loop processes all rocket booster clusters automatically
        rocket_booster_data = []
        
        loop_max = len(self.rb_cost_label_objects)
        for loop_index in range(0, loop_max):
            rb_cost_str = self.rb_cost_label_objects[loop_index].cget("text")
            rb_weight_str = self.rb_weight_label_objects[loop_index].cget("text")
            rb_space_str = self.rb_space_label_objects[loop_index].cget("text")
        
            rb_stats = {
                "cost":   self.to_float(rb_cost_str),
                "weight": self.to_float(rb_weight_str),
                "space":  self.to_float(rb_space_str),
            }
            rocket_booster_data.append(rb_stats)
        
        personal_equipment_data = []
        
        loop_max = len(self.pe_cost_label_objects)
        for loop_index in range(0, loop_max):
            pe_cost_str = self.pe_cost_label_objects[loop_index].cget("text")
            pe_weight_str = self.pe_weight_label_objects[loop_index].cget("text")
            pe_ge_str = self.pe_ge_label_objects[loop_index].cget("text")
        
            pe_stats = {
                "cost":   self.to_float(pe_cost_str),
                "weight": self.to_float(pe_weight_str),
                "ge":     self.to_float(pe_ge_str),
            }
            personal_equipment_data.append(pe_stats)
        
        cost_list: list = []
        cost_list.append(body_cost)
        cost_list.append(modificiation_cost)
        cost_list.append(chassis_cost)
        cost_list.append(six_wheel_chassis_cost)
        cost_list.append(suspension_cost)
        cost_list.append(engine_cost)
        cost_list.append(engine_mod_cost)
        cost_list.append(gas_tank_cost)
        cost_list.append(front_tire_cost)
        cost_list.append(rear_tire_cost)
        cost_list.append(outer_armor_cost)
        cost_list.append(inner_armor_cost)

        # Instantly sum up your grand totals for the whole car
        total_weapon_cost   = sum(w["cost"] for w in weapons_data)
        cost_list.append(tc_total_cost)
        total_accessories_cost = sum(a["cost"] for a in accessories_data)
        cost_list.append(total_weapon_cost)
        cost_list.append(total_accessories_cost)
        cost_list.append(active_links_cost)
        cost_list.append(active_bt_cost)

        # Sum up component armor totals instantly
        total_component_armor_cost   = sum(c["cost"] for c in component_armor_data)
        cost_list.append(total_component_armor_cost)

        # Sum up rocket booster totals instantly
        total_rocket_booster_cost = sum(r["cost"] for r in rocket_booster_data)
        cost_list.append(total_rocket_booster_cost)

        # Sum up personal equipment totals instantly
        total_personal_equipment_cost = sum(p["cost"] for p in personal_equipment_data)
        cost_list.append(total_personal_equipment_cost)
        
        weight_list: list = []
        weight_list.append(body_weight)
        weight_list.append(modificiation_weight)
        weight_list.append(engine_weight)
        weight_list.append(engine_mod_weight)
        weight_list.append(gas_tank_weight)
        weight_list.append(front_tire_weight)
        weight_list.append(rear_tire_weight)
        weight_list.append(outer_armor_weight)
        weight_list.append(inner_armor_weight)

        total_crew_weight = sum(c["weight"] for c in crew_data)
        weight_list.append(total_crew_weight)

        total_weapon_weight = sum(w["weight"] for w in weapons_data)
        weight_list.append(total_weapon_weight)
        weight_list.append(tc_total_weight)
        total_accessory_weight = sum(a["weight"] for a in accessories_data)
        weight_list.append(total_accessory_weight)

        total_component_armor_weight = sum(c["weight"] for c in component_armor_data)
        weight_list.append(total_component_armor_weight)

        total_rocket_booster_weight = sum(r["weight"] for r in rocket_booster_data)
        weight_list.append(total_rocket_booster_weight)

        total_personal_equipment_weight = sum(p["weight"] for p in personal_equipment_data)
        weight_list.append(total_personal_equipment_weight)
        
        space_list: list = []
        space_list.append(modificiation_space)
        space_list.append(engine_space)
        space_list.append(engine_mod_space)
        space_list.append(gas_tank_space)
        total_crew_space = sum(c["space"] for c in crew_data)
        space_list.append(total_crew_space)

        total_weapon_space  = sum(w["space"] for w in weapons_data)
        space_list.append(total_weapon_space)
        space_list.append(tc_total_space)
        total_accessory_space  = sum(a["space"] for a in accessories_data)
        space_list.append(total_accessory_space)

        total_component_armor_space  = sum(c["space"] for c in component_armor_data)
        space_list.append(total_component_armor_space)

        total_rocket_booster_space = sum(r["space"] for r in rocket_booster_data)
        space_list.append(total_rocket_booster_space)

        total_cost:   int = sum(cost_list)
        total_weight: int = sum(weight_list)
        total_spaces: int = body_spaces - sum(space_list)
        total_power_factors: int = engine_power_factors + engine_mod_power_factors# + engine_carb_power_factors
        total_mpg: int = engine_mpg + engine_mod_mpg

        top_speed: int = 0
        accel: int = 0
        max_accel: int = 0
        mile_range: int = 0
        if engine_type == "Gas":
            gas_gallon_qty = self.to_int(self.var_gas_gallon_qty.get())
            mile_range = total_mpg * gas_gallon_qty
            top_speed = (240 * total_power_factors) / (total_power_factors + total_weight)
        elif engine_type == "Electric":
            top_speed = (360 * total_power_factors) / (total_power_factors + total_weight)
            mile_range = 200
        else:
            top_speed = 0
        if "Streamlined" in self.selected_modifications.get():
            top_speed = top_speed * 1.1 #10% increase
        top_speed = math.floor(top_speed / 2.5) * 2.5 # round to the nearest 2.5 value

        max_weight_top_speed: int = 0
        max_weight = self.to_int(self.label_max_weight.cget("text"))
        if engine_type == "Gas":
            max_weight_top_speed = (240 * total_power_factors) / (total_power_factors + max_weight)
        elif engine_type == "Electric":
            max_weight_top_speed = (360 * total_power_factors) / (total_power_factors + max_weight)
        else:
            max_weight_top_speed = 0
        if "Streamlined" in self.selected_modifications.get():
            max_weight_top_speed = max_weight_top_speed * 1.1 #10% increase
        max_weight_top_speed = math.floor(max_weight_top_speed / 2.5) * 2.5 # round to the nearest 2.5 value

        if total_power_factors <= 0:
            max_accel = 0 # no engine, no acceleration (otherwise 0 PF >= 0 weight reads as 15)
        elif total_power_factors >= max_weight:
            max_accel = 15 + engine_mod_accel
        elif total_power_factors * 2 >= max_weight:
            max_accel = 10 + engine_mod_accel
        elif total_power_factors * 3 >= max_weight:
            max_accel = 5 + engine_mod_accel
        else:
            max_accel = 0

        if total_power_factors <= 0:
            accel = 0 # no engine, no acceleration
        elif total_power_factors >= total_weight:
            accel = 15 + engine_mod_accel
        elif total_power_factors * 2 >= total_weight:
            accel = 10 + engine_mod_accel
        elif total_power_factors * 3 >= total_weight:
            accel = 5 + engine_mod_accel
        else:
            accel = 0

        self.label_range.configure(text=str(mile_range))

        #run decimal conversions here
        self.label_total_cost.configure(text=self.float_to_str(total_cost))
        self.label_total_weight.configure(text=self.float_to_str(total_weight))
        self.label_total_space.configure(text=self.float_to_str(total_spaces))
        self.label_final_engine_mpg.configure(text=self.float_to_str(total_mpg))
        self.label_total_power_factors.configure(text=self.float_to_str(total_power_factors))
        self.label_top_speed.configure(text=self.float_to_str(top_speed))
        self.label_max_weight_top_speed.configure(text=self.float_to_str(max_weight_top_speed))
        self.label_accel.configure(text=self.float_to_str(accel))
        self.label_max_accel.configure(text=self.float_to_str(max_accel))
        self.update_all_rocket_booster_thrust()

        facings_text: str = self.facing_compilations()
        self.label_valid_spaces.configure(text=facings_text, fg="red")
        weight_text: str = ""
        space_text: str = ""
        if total_weight > max_weight:
            weight_text = "Design OverWeight"
        self.label_valid_weight.configure(text=weight_text, fg="red")
        if total_spaces < 0.0:
            space_text = "Design Has Too Many Spaces Used"
            self.label_valid_spaces.configure(text=space_text, fg="red")
        self.update_link_dropdowns()

    def float_to_str(self, input_value: float) -> str:
        """Given a float input, determine the best format for display the value as a string"""
        return_string: str = ""
        if isinstance(input_value, str): #this should be a float, but whatever
            return_string = input_value
        else:
            if input_value.is_integer():
                return_string = str(int(input_value))
            else:
                return_string = f"{input_value:.2f}"
                return_number = float(return_string)
                if return_number == 0.01:
                    return_number = 0
                if return_number.is_integer():
                    return_string = str(int(return_number))
        return return_string

    def engine_mods_recalc(self):
        engine_cost = self.to_int(self.label_engine_cost.cget("text"))
        engine_power_factors = self.to_int(self.label_engine_pf.cget("text"))
        engine_weight = self.to_int(self.label_engine_weight.cget("text"))
        engine_dp = self.to_int(self.label_engine_dp.cget("text"))
        engine_mod_cost:          float = 0.0
        engine_mod_weight:        float = 0.0
        engine_mod_space:         float = 0.0
        engine_mod_power_factors: float = 0.0
        engine_mod_mpg:           float = 0.0
        engine_mod_accel:         float = 0.0
        engine_mod_dp:            float = 0.0
        total_engine_mod_pf:      float = 0.0
        total_engine_mod_cost:    float = 0.0

        if self.to_int(self.var_engine_gas_super_charger.get()) == 1:
            engine_mod_space = engine_mod_space + 1
            engine_mod_weight = engine_weight * 0.2
            engine_mod_power_factors = engine_power_factors * 0.4
            engine_mod_cost = 3000 + engine_mod_power_factors
            total_engine_mod_cost = total_engine_mod_cost + engine_mod_cost
            total_engine_mod_pf = total_engine_mod_pf + engine_mod_power_factors
            engine_mod_accel = engine_mod_accel + 5
            engine_mod_mpg = engine_mod_mpg - 1
        if self.to_int(self.var_engine_gas_vp_turbo.get()) == 1:
            engine_mod_power_factors = engine_power_factors * 0.25
            engine_mod_cost = 2000 + engine_mod_power_factors
            total_engine_mod_pf = total_engine_mod_pf + engine_mod_power_factors
            engine_mod_accel = engine_mod_accel + 5
            total_engine_mod_cost = total_engine_mod_cost + engine_mod_cost
        if self.to_int(self.var_engine_gas_tube_headers.get()) == 1:
            engine_mod_cost = engine_cost * 0.2
            engine_mod_power_factors = engine_power_factors * 0.05
            total_engine_mod_pf = total_engine_mod_pf + engine_mod_power_factors
            total_engine_mod_cost = total_engine_mod_cost + engine_mod_cost
        if self.to_int(self.var_engine_gas_blue_print.get()) == 1:
            engine_mod_cost = engine_cost * 0.5
            engine_mod_power_factors = engine_power_factors * 0.1
            total_engine_mod_pf = total_engine_mod_pf + engine_mod_power_factors
            total_engine_mod_cost = total_engine_mod_cost + engine_mod_cost
        if self.to_int(self.var_engine_gas_turbo.get()) == 1:
            engine_mod_power_factors = engine_power_factors * 0.25
            engine_mod_cost = 1000 + engine_mod_power_factors
            total_engine_mod_pf = total_engine_mod_pf + engine_mod_power_factors
            engine_mod_accel = engine_mod_accel + 5
            total_engine_mod_cost = total_engine_mod_cost + engine_mod_cost
        if self.to_int(self.var_engine_electric_super_conductors.get()) == 1:
            engine_mod_cost = engine_cost * 0.5
            total_engine_mod_pf = total_engine_mod_pf + engine_power_factors * 0.1
            total_engine_mod_cost = total_engine_mod_cost + engine_mod_cost
        if self.to_int(self.var_engine_electric_platnium_catalysts.get()) == 1:
            engine_mod_cost = engine_cost * 0.2
            total_engine_mod_pf = total_engine_mod_pf + engine_power_factors * 0.05
            total_engine_mod_cost = total_engine_mod_cost + engine_mod_cost
        if self.to_int(self.var_engine_electric_extra_power_cells.get()) == 1:
            engine_mod_cost = engine_cost * 0.25
            engine_mod_weight = engine_weight * 0.25
            engine_mod_dp = engine_mod_dp + 0.1
            engine_mod_space = engine_mod_space + 0.1
            total_engine_mod_cost = total_engine_mod_cost + engine_mod_cost

        engine_mod_dp = engine_mod_dp * engine_dp

        return int(total_engine_mod_cost), int(engine_mod_weight), int(engine_mod_space), int(total_engine_mod_pf), int(engine_mod_mpg), int(engine_mod_dp), int(engine_mod_accel)

    def on_button_gas_qty_up(self, *args):
        gas_gallon_qty = self.to_int(self.var_gas_gallon_qty.get())
        gas_gallon_qty = gas_gallon_qty + 1
        self.var_gas_gallon_qty.set(value=gas_gallon_qty)

        if gas_gallon_qty > 0:
            gas_tank_cost = self.to_int(self.label_hidden_gas_tank_cost.cget("text"))
            gas_tank_weight = self.to_int(self.label_hidden_gas_tank_weight.cget("text"))
            gas_tank_dp = self.to_int(self.label_hidden_gas_tank_dp.cget("text"))
            gas_tank_cost = (gas_tank_cost + 40) * gas_gallon_qty
            gas_tank_weight = (gas_tank_weight + 5) * gas_gallon_qty
            self.label_gas_tank_cost.configure(text=str(gas_tank_cost))
            self.label_gas_tank_weight.configure(text=str(gas_tank_weight))
            self.label_gas_tank_dp.configure(text=str(gas_tank_dp))
        self.recalculate()

    def on_button_gas_qty_down(self, *args):
        gas_gallon_qty = self.to_int(self.var_gas_gallon_qty.get())
        gas_gallon_qty = max(gas_gallon_qty - 1, 0)
        self.var_gas_gallon_qty.set(value=gas_gallon_qty)

        if gas_gallon_qty > 0:
            gas_tank_cost = self.to_int(self.label_hidden_gas_tank_cost.cget("text"))
            gas_tank_weight = self.to_int(self.label_hidden_gas_tank_weight.cget("text"))
            gas_tank_dp = self.to_int(self.label_hidden_gas_tank_dp.cget("text"))
            gas_tank_cost = (gas_tank_cost + 40) * gas_gallon_qty
            gas_tank_weight = (gas_tank_weight + 5) * gas_gallon_qty
            self.label_gas_tank_cost.configure(text=str(gas_tank_cost))
            self.label_gas_tank_weight.configure(text=str(gas_tank_weight))
            self.label_gas_tank_dp.configure(text=str(gas_tank_dp))
        else:
            self.label_gas_tank_cost.configure(text=str(0))
            self.label_gas_tank_weight.configure(text=str(0))
            self.label_gas_tank_dp.configure(text=str(0))
        self.recalculate()

    def on_button_front_tire_qty_up(self, *args):
        front_tire_qty = self.to_int(self.var_front_tire_qty.get())
        front_tire_qty = front_tire_qty + 1
        self.var_front_tire_qty.set(value=front_tire_qty)
        self.recalculate()

    def on_button_front_tire_qty_down(self, *args):
        front_tire_qty = self.to_int(self.var_front_tire_qty.get())
        front_tire_qty = max(front_tire_qty - 1, 0)
        self.var_front_tire_qty.set(value=front_tire_qty)
        self.recalculate()

    def on_button_rear_tire_qty_up(self, *args):
        rear_tire_qty = self.to_int(self.var_rear_tire_qty.get())
        rear_tire_qty = rear_tire_qty + 1
        self.var_rear_tire_qty.set(value=rear_tire_qty)
        self.recalculate()

    def on_button_rear_tire_qty_down(self, *args):
        rear_tire_qty = self.to_int(self.var_rear_tire_qty.get())
        rear_tire_qty = max(rear_tire_qty - 1, 0)
        self.var_rear_tire_qty.set(value=rear_tire_qty)
        self.recalculate()

    def on_button_outer_armor_qty_up(self, *args):
        body_armor_cost:    float = float(self.label_hidden_body_armor_cost.cget("text")) #this could be a decimal
        body_armor_weight:  float = float(self.label_hidden_body_armor_weight.cget("text")) #this could be a decimal
        outer_armor_cost:   float = float(self.label_hidden_outer_armor_cost.cget("text"))
        sloped_armor_adjustment = self.to_int(self.var_sloped_armor.get())
        outer_armor_cost = outer_armor_cost + outer_armor_cost * sloped_armor_adjustment * 0.1
        outer_armor_weight: float = float(self.label_hidden_outer_armor_weight.cget("text"))
        outer_armor_qty: int = self.to_int(self.var_outer_armor_qty.get())
        outer_armor_qty = outer_armor_qty + 1
        self.var_outer_armor_qty.set(value=outer_armor_qty)
        total_armor_cost = outer_armor_cost * outer_armor_qty * body_armor_cost
        self.label_outer_armor_cost.configure(text=self.float_to_str(total_armor_cost))
        self.label_outer_armor_weight.configure(text=self.float_to_str(outer_armor_weight * outer_armor_qty * body_armor_weight))
        self.recalculate()

    def on_button_outer_armor_qty_down(self, *args):
        body_armor_cost:   float = float(self.label_hidden_body_armor_cost.cget("text")) #this could be a decimal
        body_armor_weight: float = float(self.label_hidden_body_armor_weight.cget("text")) #this could be a decimal
        outer_armor_cost:   float = float(self.label_hidden_outer_armor_cost.cget("text"))
        sloped_armor_adjustment = self.to_int(self.var_sloped_armor.get())
        outer_armor_cost = outer_armor_cost + outer_armor_cost * sloped_armor_adjustment * 0.1
        outer_armor_weight: float = float(self.label_hidden_outer_armor_weight.cget("text"))
        outer_armor_qty: int = self.to_int(self.var_outer_armor_qty.get())
        outer_armor_qty = max(outer_armor_qty - 1, 0)
        self.var_outer_armor_qty.set(value=outer_armor_qty)
        total_armor_cost = outer_armor_cost * outer_armor_qty * body_armor_cost
        self.label_outer_armor_cost.configure(text=self.float_to_str(total_armor_cost))
        self.label_outer_armor_weight.configure(text=self.float_to_str(outer_armor_weight * outer_armor_qty * body_armor_weight))
        self.recalculate()

    def on_button_inner_armor_qty_up(self, *args):
        body_armor_cost:   float = float(self.label_hidden_body_armor_cost.cget("text")) #this could be a decimal
        body_armor_weight: float = float(self.label_hidden_body_armor_weight.cget("text")) #this could be a decimal
        inner_armor_cost:   float = float(self.label_hidden_inner_armor_cost.cget("text"))
        sloped_armor_adjustment = self.to_int(self.var_sloped_armor.get())
        inner_armor_cost = inner_armor_cost + inner_armor_cost * sloped_armor_adjustment * 0.1
        inner_armor_weight: float = float(self.label_hidden_inner_armor_weight.cget("text"))
        inner_armor_qty = self.to_int(self.var_inner_armor_qty.get())
        inner_armor_qty = inner_armor_qty + 1
        self.var_inner_armor_qty.set(value=inner_armor_qty)
        total_armor_cost = inner_armor_cost * inner_armor_qty * body_armor_cost
        self.label_inner_armor_cost.configure(text=self.float_to_str(total_armor_cost))
        self.label_inner_armor_weight.configure(text=self.float_to_str(inner_armor_weight * inner_armor_qty * body_armor_weight))
        self.recalculate()

    def on_button_inner_armor_qty_down(self, *args):
        body_armor_cost:   float = float(self.label_hidden_body_armor_cost.cget("text")) #this could be a decimal
        body_armor_weight: float = float(self.label_hidden_body_armor_weight.cget("text")) #this could be a decimal
        inner_armor_cost:  float = float(self.label_hidden_inner_armor_cost.cget("text"))
        sloped_armor_adjustment = self.to_int(self.var_sloped_armor.get())
        inner_armor_cost = inner_armor_cost + inner_armor_cost * sloped_armor_adjustment * 0.1
        inner_armor_weight: float = float(self.label_hidden_inner_armor_weight.cget("text"))
        inner_armor_qty = self.to_int(self.var_inner_armor_qty.get())
        inner_armor_qty = max(inner_armor_qty - 1, 0)
        self.var_inner_armor_qty.set(value=inner_armor_qty)
        total_armor_cost = inner_armor_cost * inner_armor_qty * body_armor_cost
        self.label_inner_armor_cost.configure(text=self.float_to_str(total_armor_cost))
        self.label_inner_armor_weight.configure(text=self.float_to_str(inner_armor_weight * inner_armor_qty * body_armor_weight))
        self.recalculate()

    def front_tire_adjustment(self):
        front_tire_qty = self.to_int(self.var_front_tire_qty.get())
        if front_tire_qty > 0:
            tire_cost:   int = self.to_int(self.label_hidden_front_tire_cost.cget("text"))
            tire_weight: int = self.to_int(self.label_hidden_front_tire_weight.cget("text"))
            tire_dp:     int = self.to_int(self.label_hidden_front_tire_dp.cget("text"))

            hidden_body_cycle: int = self.hidden_body_cycle.cget("text")
            var_front_tire_steelbelting: int = self.to_int(self.var_front_tire_steelbelting.get())
            var_front_tire_radial:       int = self.to_int(self.var_front_tire_radial.get())
            var_front_tire_fireproof:    int = self.to_int(self.var_front_tire_fireproof.get())
            var_front_tire_offroad:      int = self.to_int(self.var_front_tire_offroad.get())
            var_front_tire_racing_slick: int = self.to_int(self.var_front_tire_racing_slick.get())
            if hidden_body_cycle == 1:
                tire_weight = tire_weight / 2
            tire_cost_adjustment: float = 0.0
            tire_weight_adjustment: float = 0.0
            tire_dp_adjustment: float = 0.0
            tire_dp_adjustment_raw: int = 0
            #radials only add HC if all four tires are radials.  Slicks add +1 for each matched pair
            tire_hc_adjustment = self.calculate_tire_hc_adjustment(front=True)
            self.label_hidden_front_tire_hc.configure(text=str(tire_hc_adjustment))

            self.hc_addition()
            tire_weight_adjustment_raw: int = 0
            if var_front_tire_steelbelting == 1:
            #Steelbelting .5 .5 .25 0
                tire_cost_adjustment   = tire_cost_adjustment   + 0.5
                tire_weight_adjustment = tire_weight_adjustment + 0.5
                tire_dp_adjustment     = tire_dp_adjustment     + 0.25
            if var_front_tire_radial       == 1:
            #Radial	1.5 .2 -1 1
                tire_cost_adjustment   = tire_cost_adjustment   + 1.5
                tire_weight_adjustment = tire_weight_adjustment + 0.2
                tire_dp_adjustment_raw = tire_dp_adjustment_raw - 1
                tire_hc_adjustment     = tire_hc_adjustment     + 0.5 #radials on front and back required, check if tire quantity is 4, then adjust to +1
            if var_front_tire_fireproof    == 1:
            #Fireproof 1 0 0 0
                tire_cost_adjustment   = tire_cost_adjustment   + 1.0
            if var_front_tire_offroad      == 1:
            #Off-Road .2 +5 0 +1
                tire_cost_adjustment   = tire_cost_adjustment   + 0.2
                tire_weight_adjustment_raw = tire_weight_adjustment_raw + 5
                tire_hc_adjustment     = tire_hc_adjustment     + 0.5 #off-road on front and back required, check if tire quantity is 4, then adjust to +1
            if var_front_tire_racing_slick == 1:
            #Racing Slick 3 1 +1 +2
                tire_cost_adjustment   = tire_cost_adjustment   + 3.0
                tire_weight_adjustment = tire_weight_adjustment + 1
                tire_dp_adjustment_raw = tire_dp_adjustment_raw - 1
                tire_hc_adjustment     = tire_hc_adjustment     + 1.0 #radials on front and back required, check if tire quantity is 4, then adjust to +1

            tire_cost = (tire_cost + tire_cost * tire_cost_adjustment) * front_tire_qty
            tire_weight = ((tire_weight + tire_weight * tire_weight_adjustment) + tire_weight_adjustment_raw) * front_tire_qty
            tire_dp = tire_dp + tire_dp * tire_dp_adjustment + tire_dp_adjustment_raw

            self.label_front_tire_cost.configure(text=str(int(tire_cost)))
            self.label_front_tire_weight.configure(text=str(int(tire_weight)))
            self.label_front_tire_dp.configure(text=str(int(tire_dp)))
        else:
            self.label_front_tire_cost.configure(text=str(0))
            self.label_front_tire_weight.configure(text=str(0))
            self.label_front_tire_dp.configure(text=str(0))
            self.label_hidden_front_tire_hc.configure(text=str(0))
            self.hc_addition()

    def rear_tire_adjustment(self):
        rear_tire_qty = self.to_int(self.var_rear_tire_qty.get())
        if rear_tire_qty > 0:
            tire_cost:   int = self.to_int(self.label_hidden_rear_tire_cost.cget("text"))
            tire_weight: int = self.to_int(self.label_hidden_rear_tire_weight.cget("text"))
            tire_dp:     int = self.to_int(self.label_hidden_rear_tire_dp.cget("text"))

            hidden_body_cycle: int = self.hidden_body_cycle.cget("text")
            var_rear_tire_steelbelting: int = self.to_int(self.var_rear_tire_steelbelting.get())
            var_rear_tire_radial:       int = self.to_int(self.var_rear_tire_radial.get())
            var_rear_tire_fireproof:    int = self.to_int(self.var_rear_tire_fireproof.get())
            var_rear_tire_offroad:      int = self.to_int(self.var_rear_tire_offroad.get())
            var_rear_tire_racing_slick: int = self.to_int(self.var_rear_tire_racing_slick.get())
            if hidden_body_cycle == 1:
                tire_weight = tire_weight / 2
            tire_cost_adjustment: float = 0.0
            tire_weight_adjustment: float = 0.0
            tire_dp_adjustment: float = 0.0
            tire_dp_adjustment_raw: int = 0
            #radials only add HC if all four tires are radials.  Slicks add +1 for each matched pair
            tire_hc_adjustment: float = float(rear_tire_qty * var_rear_tire_radial * 0.25) + (rear_tire_qty * var_rear_tire_racing_slick * 0.5)
            self.label_hidden_rear_tire_hc.configure(text=str(tire_hc_adjustment))
            #radials only add HC if all four tires are radials.  Slicks add +1 for each matched pair
            tire_hc_adjustment = self.calculate_tire_hc_adjustment(front=False)
            self.label_hidden_rear_tire_hc.configure(text=str(tire_hc_adjustment))

            self.hc_addition()
            tire_weight_adjustment_raw: int = 0
            if var_rear_tire_steelbelting == 1:
            #Steelbelting .5 .5 .25 0
                tire_cost_adjustment   = tire_cost_adjustment   + 0.5
                tire_weight_adjustment = tire_weight_adjustment + 0.5
                tire_dp_adjustment     = tire_dp_adjustment     + 0.25
            if var_rear_tire_radial       == 1:
            #Radial	1.5 .2 -1 1
                tire_cost_adjustment   = tire_cost_adjustment   + 1.5
                tire_weight_adjustment = tire_weight_adjustment + 0.2
                tire_dp_adjustment_raw = tire_dp_adjustment_raw - 1
                tire_hc_adjustment     = tire_hc_adjustment     + 0.5 #radials on front and back required, check if tire quantity is 4, then adjust to +1
            if var_rear_tire_fireproof    == 1:
            #Fireproof 1 0 0 0
                tire_cost_adjustment   = tire_cost_adjustment   + 1.0
            if var_rear_tire_offroad      == 1:
            #Off-Road .2 +5 0 +1
                tire_cost_adjustment   = tire_cost_adjustment   + 0.2
                tire_weight_adjustment_raw = tire_weight_adjustment_raw + 5
                tire_hc_adjustment     = tire_hc_adjustment     + 0.5 #off-road on front and back required, check if tire quantity is 4, then adjust to +1
            if var_rear_tire_racing_slick == 1:
            #Racing Slick 3 1 +1 +2
                tire_cost_adjustment   = tire_cost_adjustment   + 3.0
                tire_weight_adjustment = tire_weight_adjustment + 1
                tire_dp_adjustment_raw = tire_dp_adjustment_raw - 1
                tire_hc_adjustment     = tire_hc_adjustment     + 1.0 #radials on front and back required, check if tire quantity is 4, then adjust to +1

            tire_cost = (tire_cost + tire_cost * tire_cost_adjustment) * rear_tire_qty
            tire_weight = ((tire_weight + tire_weight * tire_weight_adjustment) + tire_weight_adjustment_raw) * rear_tire_qty
            tire_dp = tire_dp + tire_dp * tire_dp_adjustment + tire_dp_adjustment_raw

            self.label_rear_tire_cost.configure(text=str(int(tire_cost)))
            self.label_rear_tire_weight.configure(text=str(int(tire_weight)))
            self.label_rear_tire_dp.configure(text=str(int(tire_dp)))
        else:
            self.label_rear_tire_cost.configure(text=str(0))
            self.label_rear_tire_weight.configure(text=str(0))
            self.label_rear_tire_dp.configure(text=str(0))
            self.label_hidden_rear_tire_hc.configure(text=str(0))
            self.hc_addition()

    def calculate_tire_hc_adjustment(self, front: bool) -> float:
        """Calculate the HC contribution for the tire settings"""
        hc_tire_count: int = 0
        hc_partial_tire_count: int = 0
        if front:
            local_tire_qty          = self.to_int(self.var_front_tire_qty.get())
            local_tire_radial       = self.to_int(self.var_front_tire_radial.get())
            local_tire_racing_slick = self.to_int(self.var_front_tire_racing_slick.get())
            local_tire_off_road     = self.to_int(self.var_front_tire_offroad.get())
        else:
            local_tire_qty          = self.to_int(self.var_rear_tire_qty.get())
            local_tire_radial       = self.to_int(self.var_rear_tire_radial.get())
            local_tire_racing_slick = self.to_int(self.var_rear_tire_racing_slick.get())
            local_tire_off_road     = self.to_int(self.var_rear_tire_offroad.get())
        body_type: str = self.selected_body.get()
        if body_type in ["Light Cycle", "Medium Cycle", "Heavy Cycle"]: # two wheels
            hc_tire_count = 2
            hc_partial_tire_count = 1
        elif body_type in ["Light SideCar", "Heavy SideCar"]: # one wheel
            hc_tire_count = 1
            hc_partial_tire_count = 1
        elif body_type in ["Light Trike", "Medium Trike", "Heavy Trike", "x-Hvy Trike"]:
            hc_tire_count = 3
            if front:
                hc_partial_tire_count = 1
            else:
                hc_partial_tire_count = 2
        elif body_type in ["Rev. Light Trike", "Rev. Medium Trike", "Rev. Heavy Trike", "Rev. X-Hvy Trike"]:
            hc_tire_count = 3
            if front:
                hc_partial_tire_count = 2
            else:
                hc_partial_tire_count = 1
        else:
            hc_tire_count = 4
            hc_partial_tire_count = 2
            six_wheel_status: int = self.to_int(self.var_six_wheel_chassis.get())
            if six_wheel_status == 1: #change the formula to account for six wheels
                hc_tire_count = 6
                if front:
                    hc_partial_tire_count = 2
                else:
                    hc_partial_tire_count = 4

        radial_tire_count:   int = local_tire_qty * local_tire_radial
        slick_tire_count:    int = local_tire_qty * local_tire_racing_slick
        off_road_tire_count: int = local_tire_qty * local_tire_off_road
        tire_hc_adjustment: float = 0.0
        if radial_tire_count == hc_tire_count: #full load
            tire_hc_adjustment = tire_hc_adjustment + 1
        elif radial_tire_count >= hc_partial_tire_count: #just the front two tires, partial credit
            tire_hc_adjustment = tire_hc_adjustment + 0.5
        if slick_tire_count == hc_tire_count: #full load
            tire_hc_adjustment = tire_hc_adjustment + 2
        elif slick_tire_count >= hc_partial_tire_count: #just the front two tires, partial credit
            tire_hc_adjustment = tire_hc_adjustment + 1
        if off_road_tire_count == hc_tire_count: #full load
            tire_hc_adjustment = tire_hc_adjustment + 1
        elif off_road_tire_count >= hc_partial_tire_count:
            tire_hc_adjustment = tire_hc_adjustment + 0.5 # partial load
        return tire_hc_adjustment

    def hc_addition(self):
        addition_list: list = []
        body_type: str = self.selected_body.get()
        if body_type in ["Pickup", "Pickup, 1 Spc Ext. Cab", "Pickup, 2 Spc Ext. Cab", "Camper", "Van"]:
            total_weight: float = float(self.label_total_weight.cget("text"))
            if total_weight >= 5500:
                self.label_hidden_body_hc.configure(text="-1")
            else:
                self.label_hidden_body_hc.configure(text="0")
    
        addition_list.append(int(self.label_hidden_body_hc.cget("text")))
        addition_list.append(int(self.label_hc.cget("text")))
        addition_list.append(float(self.label_hidden_front_tire_hc.cget("text")))
        addition_list.append(float(self.label_hidden_rear_tire_hc.cget("text")))
    
        for hc_var in self.accessory_hc_string_vars:
            addition_list.append(self.to_float(hc_var.get()))
    
        local_total = sum(addition_list)
        self.label_max_hc.configure(text=self.float_to_str(float(local_total)))
    
    def get_body_dictionaries(self):
        self.body_list = []
        entry_dict: dict = {'Body': "Body",                   'Cost': 0,    'Weight': 0,    'Total Weight': 0,    'Total Spaces': 0,  'Cargo Spaces': 0,  'Armor Cost/Point': 0,  'Armor Weight/Point': 0,  'To-Hit Mod (side)': 0,  'Max Turret':-1, "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Light Cycle",            'Cost': 200,  'Weight': 250,  'Total Weight': 800,  'Total Spaces': 4,  'Cargo Spaces': 0,  'Armor Cost/Point': 10, 'Armor Weight/Point': 4,  'To-Hit Mod (side)': -2, 'Max Turret':-1, "Cycle": 1}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Medium Cycle",           'Cost': 300,  'Weight': 300,  'Total Weight': 1100, 'Total Spaces': 5,  'Cargo Spaces': 0,  'Armor Cost/Point': 11, 'Armor Weight/Point': 5,  'To-Hit Mod (side)': -2, 'Max Turret':-1, "Cycle": 1}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Heavy Cycle",            'Cost': 400,  'Weight': 350,  'Total Weight': 1300, 'Total Spaces': 7,  'Cargo Spaces': 0,  'Armor Cost/Point': 12, 'Armor Weight/Point': 6,  'To-Hit Mod (side)': -2, 'Max Turret':-1, "Cycle": 1}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Light SideCar",          'Cost': 300,  'Weight': 200,  'Total Weight': 400,  'Total Spaces': 2,  'Cargo Spaces': 0,  'Armor Cost/Point': 5,  'Armor Weight/Point': 5,  'To-Hit Mod (side)': -2, 'Max Turret':-1, "Cycle": 1}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Heavy SideCar",          'Cost': 450,  'Weight': 350,  'Total Weight': 750,  'Total Spaces': 3,  'Cargo Spaces': 0,  'Armor Cost/Point': 5,  'Armor Weight/Point': 6,  'To-Hit Mod (side)': -2, 'Max Turret':-1, "Cycle": 1}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Light Trike",            'Cost': 250,  'Weight': 300,  'Total Weight': 1600, 'Total Spaces': 8,  'Cargo Spaces': 0,  'Armor Cost/Point': 11, 'Armor Weight/Point': 5,  'To-Hit Mod (side)': -2, 'Max Turret':0,  "Cycle": 1}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Medium Trike",           'Cost': 300,  'Weight': 500,  'Total Weight': 2100, 'Total Spaces': 10, 'Cargo Spaces': 0,  'Armor Cost/Point': 12, 'Armor Weight/Point': 6,  'To-Hit Mod (side)': -1, 'Max Turret':1,  "Cycle": 1}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Heavy Trike",            'Cost': 400,  'Weight': 700,  'Total Weight': 2800, 'Total Spaces': 12, 'Cargo Spaces': 0,  'Armor Cost/Point': 14, 'Armor Weight/Point': 7,  'To-Hit Mod (side)': -1, 'Max Turret':2,  "Cycle": 1}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "x-Hvy Trike",            'Cost': 550,  'Weight': 950,  'Total Weight': 3500, 'Total Spaces': 14, 'Cargo Spaces': 0,  'Armor Cost/Point': 16, 'Armor Weight/Point': 8,  'To-Hit Mod (side)': 0,  'Max Turret':2,  "Cycle": 1}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Rev. Light Trike",       'Cost': 375,  'Weight': 300,  'Total Weight': 1600, 'Total Spaces': 7,  'Cargo Spaces': 0,  'Armor Cost/Point': 11, 'Armor Weight/Point': 5,  'To-Hit Mod (side)': -2, 'Max Turret':0,  "Cycle": 1}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Rev. Medium Trike",      'Cost': 450,  'Weight': 500,  'Total Weight': 2100, 'Total Spaces': 9,  'Cargo Spaces': 0,  'Armor Cost/Point': 12, 'Armor Weight/Point': 6,  'To-Hit Mod (side)': -1, 'Max Turret':1,  "Cycle": 1}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Rev. Heavy Trike",       'Cost': 600,  'Weight': 700,  'Total Weight': 2800, 'Total Spaces': 11, 'Cargo Spaces': 0,  'Armor Cost/Point': 14, 'Armor Weight/Point': 7,  'To-Hit Mod (side)': -1, 'Max Turret':2,  "Cycle": 1}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Rev. X-Hvy Trike",       'Cost': 825,  'Weight': 950,  'Total Weight': 3500, 'Total Spaces': 13, 'Cargo Spaces': 0,  'Armor Cost/Point': 16, 'Armor Weight/Point': 8,  'To-Hit Mod (side)': 0,  'Max Turret':2,  "Cycle": 1}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Subcompact",             'Cost': 300,  'Weight': 1000, 'Total Weight': 2300, 'Total Spaces': 7,  'Cargo Spaces': 0,  'Armor Cost/Point': 11, 'Armor Weight/Point': 5,  'To-Hit Mod (side)': -1, 'Max Turret':0,  "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Compact",                'Cost': 400,  'Weight': 1300, 'Total Weight': 3700, 'Total Spaces': 10, 'Cargo Spaces': 0,  'Armor Cost/Point': 13, 'Armor Weight/Point': 6,  'To-Hit Mod (side)': -1, 'Max Turret':1,  "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Mid-Sized",              'Cost': 600,  'Weight': 1600, 'Total Weight': 4800, 'Total Spaces': 13, 'Cargo Spaces': 0,  'Armor Cost/Point': 16, 'Armor Weight/Point': 8,  'To-Hit Mod (side)': 0,  'Max Turret':2,  "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Sedan",                  'Cost': 700,  'Weight': 1700, 'Total Weight': 5100, 'Total Spaces': 16, 'Cargo Spaces': 0,  'Armor Cost/Point': 18, 'Armor Weight/Point': 9,  'To-Hit Mod (side)': 0,  'Max Turret':2,  "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Luxury",                 'Cost': 800,  'Weight': 1800, 'Total Weight': 5500, 'Total Spaces': 19, 'Cargo Spaces': 0,  'Armor Cost/Point': 20, 'Armor Weight/Point': 10, 'To-Hit Mod (side)': 0,  'Max Turret':2,  "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Station Wagon",          'Cost': 800,  'Weight': 1800, 'Total Weight': 5500, 'Total Spaces': 14, 'Cargo Spaces': 7,  'Armor Cost/Point': 20, 'Armor Weight/Point': 10, 'To-Hit Mod (side)': 0,  'Max Turret':2,  "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Pickup",                 'Cost': 900,  'Weight': 2100, 'Total Weight': 6500, 'Total Spaces': 13, 'Cargo Spaces': 11, 'Armor Cost/Point': 22, 'Armor Weight/Point': 11, 'To-Hit Mod (side)': 0,  'Max Turret':2,  "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Pickup, 1 Spc Ext. Cab", 'Cost': 1900, 'Weight': 2200, 'Total Weight': 6500, 'Total Spaces': 14, 'Cargo Spaces': 10, 'Armor Cost/Point': 22, 'Armor Weight/Point': 11, 'To-Hit Mod (side)': 0,  'Max Turret':2,  "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Pickup, 2 Spc Ext. Cab", 'Cost': 2400, 'Weight': 2350, 'Total Weight': 6500, 'Total Spaces': 16, 'Cargo Spaces': 12, 'Armor Cost/Point': 24, 'Armor Weight/Point': 12, 'To-Hit Mod (side)': 0,  'Max Turret':2,  "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Camper",                 'Cost': 1400, 'Weight': 2300, 'Total Weight': 6500, 'Total Spaces': 17, 'Cargo Spaces': 7,  'Armor Cost/Point': 30, 'Armor Weight/Point': 14, 'To-Hit Mod (side)': 0,  'Max Turret':3,  "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Van",                    'Cost': 1000, 'Weight': 2000, 'Total Weight': 6000, 'Total Spaces': 24, 'Cargo Spaces': 6,  'Armor Cost/Point': 30, 'Armor Weight/Point': 14, 'To-Hit Mod (side)': 0,  'Max Turret':3,  "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Formula One/Indy",       'Cost': 6500, 'Weight': 600,  'Total Weight': 4000, 'Total Spaces': 15, 'Cargo Spaces': 0,  'Armor Cost/Point': 22, 'Armor Weight/Point': 10, 'To-Hit Mod (side)': 0,  'Max Turret':2,  "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Can-Am",                 'Cost': 6500, 'Weight': 800,  'Total Weight': 4500, 'Total Spaces': 18, 'Cargo Spaces': 0,  'Armor Cost/Point': 24, 'Armor Weight/Point': 12, 'To-Hit Mod (side)': 0,  'Max Turret':2,  "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Sprint",                 'Cost': 5600, 'Weight': 300,  'Total Weight': 3200, 'Total Spaces': 10, 'Cargo Spaces': 0,  'Armor Cost/Point': 15, 'Armor Weight/Point': 7,  'To-Hit Mod (side)': 0,  'Max Turret':2,  "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Funny Car",              'Cost': 6600, 'Weight': 700,  'Total Weight': 4500, 'Total Spaces': 20, 'Cargo Spaces': 0,  'Armor Cost/Point': 26, 'Armor Weight/Point': 13, 'To-Hit Mod (side)': 0,  'Max Turret':2,  "Cycle": 0}
        self.body_list.append(entry_dict)
        entry_dict: dict = {'Body': "Dragster",               'Cost': 6200, 'Weight': 600,  'Total Weight': 4000, 'Total Spaces': 16, 'Cargo Spaces': 0,  'Armor Cost/Point': 20, 'Armor Weight/Point': 8,  'To-Hit Mod (side)': 0,  'Max Turret':2,  "Cycle": 0}
        self.body_list.append(entry_dict)

    def get_modifications_dictionaries(self):
        self.modifications_list = []
        entry_dict: dict = {'Modification': "No Mods", 'Cost': 0, 'Weight': 0, 'Spaces': 0, 'Cargo Spaces': 0}
        self.modifications_list.append(entry_dict)
        entry_dict: dict = {'Modification': "CA Frame", 'Cost': 4, 'Weight': -0.5, 'Spaces': 0, 'Cargo Spaces': 0}
        self.modifications_list.append(entry_dict)
        entry_dict: dict = {'Modification': "Streamlined", 'Cost': .5, 'Weight': 0, 'Spaces': 0.1, 'Cargo Spaces': 0.1}
        self.modifications_list.append(entry_dict)
        entry_dict: dict = {'Modification': "CA/Streamlined", 'Cost': 5, 'Weight': -0.5, 'Spaces':0.1, 'Cargo Spaces': 0.1}
        self.modifications_list.append(entry_dict)

    def get_chassis_dictionaries(self):
        self.chassis_list = []
        entry_dict: dict = {'Chassis': "Chassis", 'Cost': 0, 'Max Weight': 1}
        self.chassis_list.append(entry_dict)
        entry_dict: dict = {'Chassis': "Cycle Chassis", 'Cost': 0, 'Max Weight': 1}
        self.chassis_list.append(entry_dict)
        entry_dict: dict = {'Chassis': "Light Chassis", 'Cost': -0.2, 'Max Weight': 0.9}
        self.chassis_list.append(entry_dict)
        entry_dict: dict = {'Chassis': "Standard Chassis", 'Cost': 0, 'Max Weight': 1}
        self.chassis_list.append(entry_dict)
        entry_dict: dict = {'Chassis': "Heavy Chassis", 'Cost': 0.5, 'Max Weight': 1.1}
        self.chassis_list.append(entry_dict)
        entry_dict: dict = {'Chassis': "Ext Heavy Chassis", 'Cost': 1.0, 'Max Weight': 1.2}
        self.chassis_list.append(entry_dict)

    def get_suspension_dictionaries(self):
        self.suspension_list = []
        entry_dict: dict = {'Suspension': "Suspension", 'Cost': 0, 'HC': 0, "Van HC": -6, "Sub HC": -6}
        self.suspension_list.append(entry_dict)
        entry_dict: dict = {'Suspension': "Cycle Light Suspension",    'Cost': 0,   'HC': 0, "Van HC": -6, "Sub HC": -6}
        self.suspension_list.append(entry_dict)
        entry_dict: dict = {'Suspension': "Cycle Improved Suspension", 'Cost': 1,   'HC': 1, "Van HC": -6, "Sub HC": -6}
        self.suspension_list.append(entry_dict)
        entry_dict: dict = {'Suspension': "Cycle - Heavy Suspension",  'Cost': 2,   'HC': 2, "Van HC": -6, "Sub HC": -6}
        self.suspension_list.append(entry_dict)
        entry_dict: dict = {'Suspension': "Cycle - OR Suspension",     'Cost': 3,   'HC': 2, "Van HC": -6, "Sub HC": -6}
        self.suspension_list.append(entry_dict)
        entry_dict: dict = {'Suspension': "Light Suspension",          'Cost': 0,   'HC': 1, "Van HC": 0,  "Sub HC": 2}
        self.suspension_list.append(entry_dict)
        entry_dict: dict = {'Suspension': "Improved Suspension",       'Cost': 1,   'HC': 2, "Van HC": 1,  "Sub HC": 3}
        self.suspension_list.append(entry_dict)
        entry_dict: dict = {'Suspension': "Heavy Suspension",          'Cost': 1.5, 'HC': 3, "Van HC": 2,  "Sub HC": 4}
        self.suspension_list.append(entry_dict)
        entry_dict: dict = {'Suspension': "Off-Road Suspension",       'Cost': 5,   'HC': 2, "Van HC": 1,  "Sub HC": 3}
        self.suspension_list.append(entry_dict)
        entry_dict: dict = {'Suspension': "Racing Suspension",         'Cost': 0,   'HC': 5, "Van HC": -6, "Sub HC": -6}
        self.suspension_list.append(entry_dict)

    def get_engines_dictionaries(self):
        self.engine_list = []
        entry_dict: dict = {'Engine': "Engine", 'Cost': 0, 'Weight': 0, 'Spaces': 0, "DP": 0, "Power Factors": 0, "Base MPG": 0, "Type": "None"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "10 cid IC Engine",            'Cost': 400,   'Weight': 60,   'Spaces': 1,  "DP": 1,  "Power Factors": 300,   "Base MPG": 80, "Type": "Gas"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "30 cid IC Engine",            'Cost': 750,   'Weight': 115,  'Spaces': 1,  "DP": 2,  "Power Factors": 500,   "Base MPG": 70, "Type": "Gas"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "50 cid IC Engine",            'Cost': 1250,  'Weight': 150,  'Spaces': 1,  "DP": 3,  "Power Factors": 700,   "Base MPG": 60, "Type": "Gas"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "100 cid IC Engine",           'Cost': 2500,  'Weight': 265,  'Spaces': 2,  "DP": 6,  "Power Factors": 1300,  "Base MPG": 50, "Type": "Gas"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "150 cid IC Engine",           'Cost': 4000,  'Weight': 375,  'Spaces': 3,  "DP": 9,  "Power Factors": 1900,  "Base MPG": 45, "Type": "Gas"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "200 cid IC Engine",           'Cost': 5500,  'Weight': 480,  'Spaces': 4,  "DP": 12, "Power Factors": 2500,  "Base MPG": 35, "Type": "Gas"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "250 cid IC Engine",           'Cost': 6500,  'Weight': 715,  'Spaces': 5,  "DP": 14, "Power Factors": 3200,  "Base MPG": 28, "Type": "Gas"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "300 cid IC Engine",           'Cost': 7800,  'Weight': 825,  'Spaces': 6,  "DP": 16, "Power Factors": 4000,  "Base MPG": 22, "Type": "Gas"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "350 cid IC Engine",           'Cost': 9500,  'Weight': 975,  'Spaces': 7,  "DP": 19, "Power Factors": 5000,  "Base MPG": 18, "Type": "Gas"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "400 cid IC Engine",           'Cost': 10500, 'Weight': 1050, 'Spaces': 8,  "DP": 22, "Power Factors": 6300,  "Base MPG": 15, "Type": "Gas"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "450 cid IC Engine",           'Cost': 11700, 'Weight': 1125, 'Spaces': 9,  "DP": 24, "Power Factors": 7800,  "Base MPG": 13, "Type": "Gas"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "500 cid IC Engine",           'Cost': 13000, 'Weight': 1200, 'Spaces': 10, "DP": 26, "Power Factors": 9500,  "Base MPG": 12, "Type": "Gas"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "700 cid IC Engine",           'Cost': 19000, 'Weight': 1275, 'Spaces': 14, "DP": 30, "Power Factors": 13000, "Base MPG": 10, "Type": "Gas"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "Small Cycle Power Plant",     'Cost': 500,   'Weight': 100,  'Spaces': 1,  "DP": 2,  "Power Factors": 400,   "Base MPG": 0, "Type": "Electric"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "Medium Cycle Power Plant",    'Cost': 1000,  'Weight': 150,  'Spaces': 1,  "DP": 3,  "Power Factors": 600,   "Base MPG": 0, "Type": "Electric"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "Large Cycle Power Plant",     'Cost': 1500,  'Weight': 175,  'Spaces': 2,  "DP": 4,  "Power Factors": 800,   "Base MPG": 0, "Type": "Electric"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "Super Cycle Power Plant",     'Cost': 2000,  'Weight': 200,  'Spaces': 2,  "DP": 5,  "Power Factors": 1000,  "Base MPG": 0, "Type": "Electric"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "Super Trike Power Plant",     'Cost': 3000,  'Weight': 250,  'Spaces': 3,  "DP": 6,  "Power Factors": 1200,  "Base MPG": 0, "Type": "Electric"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "Small Electric Power Plant",  'Cost': 500,   'Weight': 500,  'Spaces': 3,  "DP": 5,  "Power Factors": 800,   "Base MPG": 0, "Type": "Electric"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "Medium Electric Power Plant", 'Cost': 1000,  'Weight': 700,  'Spaces': 4,  "DP": 8,  "Power Factors": 1400,  "Base MPG": 0, "Type": "Electric"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "Large Electric Power Plant",  'Cost': 2000,  'Weight': 900,  'Spaces': 5,  "DP": 10, "Power Factors": 2000,  "Base MPG": 0, "Type": "Electric"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "Super Power Plant",           'Cost': 3000,  'Weight': 1100, 'Spaces': 6,  "DP": 12, "Power Factors": 2600,  "Base MPG": 0, "Type": "Electric"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "Sport Power Plant",           'Cost': 6000,  'Weight': 1000, 'Spaces': 6,  "DP": 12, "Power Factors": 3000,  "Base MPG": 0, "Type": "Electric"}
        self.engine_list.append(entry_dict)
        entry_dict: dict = {'Engine': "ThunderCat Power Plant",      'Cost': 12000, 'Weight': 2000, 'Spaces': 8,  "DP": 15, "Power Factors": 6700,  "Base MPG": 0, "Type": "Electric"}
        self.engine_list.append(entry_dict)

    def get_gas_tank_dictionaries(self):
        self.gas_tank_list = []
        entry_dict: dict = {"Gas Tank": "Gas Tank",          "Cost": 0,  "Weight": 0,  "DP": 0}
        self.gas_tank_list.append(entry_dict)
        entry_dict: dict = {"Gas Tank": "Electric",          "Cost": 0,  "Weight": 0,  "DP": 0}
        self.gas_tank_list.append(entry_dict)
        entry_dict: dict = {"Gas Tank": "Economy Gas Tank",  "Cost": 2,  "Weight": 1,  "DP": 2}
        self.gas_tank_list.append(entry_dict)
        entry_dict: dict = {"Gas Tank": "Hvy-Duty Gas Tank", "Cost": 5,  "Weight": 2,  "DP": 4}
        self.gas_tank_list.append(entry_dict)
        entry_dict: dict = {"Gas Tank": "Racing Gas Tank",   "Cost": 10, "Weight": 5,  "DP": 4}
        self.gas_tank_list.append(entry_dict)
        entry_dict: dict = {"Gas Tank": "Duelling Gas Tank", "Cost": 25, "Weight": 10, "DP": 8}
        self.gas_tank_list.append(entry_dict)

    def get_tires_dictionaries(self):
        self.tires_list = []
        entry_dict: dict = {"Tires": "Tires",            "Cost": 0,    "Weight": 0,   "DP": 0}
        self.tires_list.append(entry_dict)
        entry_dict: dict = {"Tires": "Standard Tires",   "Cost": 50,   "Weight": 30,  "DP": 4}
        self.tires_list.append(entry_dict)
        entry_dict: dict = {"Tires": "Heavy Duty Tires", "Cost": 100,  "Weight": 40,  "DP": 6}
        self.tires_list.append(entry_dict)
        entry_dict: dict = {"Tires": "PR Tires",         "Cost": 200,  "Weight": 50,  "DP": 9}
        self.tires_list.append(entry_dict)
        entry_dict: dict = {"Tires": "Solid Tires",      "Cost": 500,  "Weight": 75,  "DP": 12}
        self.tires_list.append(entry_dict)
        entry_dict: dict = {"Tires": "Plasticore Tires", "Cost": 1000, "Weight": 150, "DP": 25}
        self.tires_list.append(entry_dict)

    def get_accessories_dictionaries(self):
        self.accessories_list = []
        entry_dict: dict = {"Accessory Name": "Accessory",                                    "Cost": "0",     "Space": "0",    "Weight": "0",     "DP": "",   "Notes": "", "Turret Size": -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Active Suspension",                            "Cost": "4000",  "Space": "1",	"Weight": "100",   "DP": "",   "Notes": "+1 Added to HC", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Anti-Lock Brakes",                             "Cost": "1000",  "Space": "",	    "Weight": "",      "DP": "",   "Notes": "No tire dam from hvy braking. Braking hazards -D1for bad road surfaces", "Turret Size": -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Blow Through Concealment",                     "Cost": "100",   "Space": "",	    "Weight": "10",    "DP": "",   "Notes": "EACH!", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Bumper Spikes",                                "Cost": "150",   "Space": "",	    "Weight": "70",    "DP": "",   "Notes": "1D in collisions", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Bumper Trigger",                               "Cost": "50",    "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Fire Extinguisher (FE)",                       "Cost": "300",   "Space": "1",    "Weight": "150",   "DP": "",   "Notes": "Will put out fire on 1 - 3 (1 - 2 with gas) on 1D6", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Fire Retardant Insulators",                    "Cost": "150",   "Space": "1",	"Weight": "25",    "DP": "",   "Notes": " PER SPACE PROTECTED", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Heavy-duty Brakes",                            "Cost": "600",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "One purchase per vehicle", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Heavy-duty Shock Absorbers",                   "Cost": "2400",  "Space": "",	    "Weight": "30",    "DP": "",   "Notes": "Reduce All Road Hazards by D1, D0 do not force Control Rolls; one purchase only", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "High Torque Motors (HTM)",                     "Cost": "600",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Adds 5 to acceleration when engaged; Top speed reduced by 1/4; buy just one", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "HTMs, Heavy Duty (HDHTM)",                     "Cost": "1200",  "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Doubles base accel. When engaged; Top speed reduced 1/3; buy just one", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Improved FE (IFE)",                            "Cost": "500",   "Space": "1",	"Weight": "200",   "DP": "",   "Notes": "Will put out fire on 1 - 4 (1 - 3 with gas) on 1D6", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Ramplate",                                     "Cost": "0",     "Space": "",	    "Weight": "0",     "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Spoiler/Airdam, Plastic",                      "Cost": "0",   "Space": "",	    "Weight": "0",   "DP": "",   "Notes": "Must have two for full effect!", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Spoiler/Airdam, Metal",                        "Cost": "0",   "Space": "",	    "Weight": "0",   "DP": "",   "Notes": "Must have two for full effect!", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Turret - Zero-space",                          "Cost": "750",   "Space": "1",	"Weight": "75",    "DP": "",   "Notes": "Uses 1spc For Targeting Laser Only.", "Turret Size":  0, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Turret - One Space",                           "Cost": "1000",  "Space": "0",	"Weight": "150",   "DP": "",   "Notes": "Uses 1spc GIVES 1 Spc for Weap.Compact +", "Turret Size":  1, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Turret - Two-space",                           "Cost": "1500",  "Space": "0",	"Weight": "200",   "DP": "",   "Notes": "Uses 2spc GIVES 2 Spc for Weap. Midsize +", "Turret Size":  2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Turret - Three-space",                         "Cost": "2500",  "Space": "-1",	"Weight": "300",   "DP": "",   "Notes": "Uses 2spc but GIVES 3 Spc for Weap. Camper +", "Turret Size":  3, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelguards, Front Left - Plastic",            "Cost": "10",    "Space": "", 	"Weight": "4",     "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": -1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelguards, Front Right - Plastic",           "Cost": "10",    "Space": "", 	"Weight": "4",     "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": -1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelguards, Front Left - Metal",              "Cost": "25",    "Space": "",	    "Weight": "20",    "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": -1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelguards, Front Right - Metal",             "Cost": "25",    "Space": "",	    "Weight": "20",    "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": -1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelguards, Rear Left - Plastic",             "Cost": "10",    "Space": "",	    "Weight": "4",     "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": -1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelguards, Rear Right - Plastic",            "Cost": "10",    "Space": "",	    "Weight": "4",     "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": -1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelguards, Rear Left - Metal",               "Cost": "25",    "Space": "",	    "Weight": "20",    "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": -1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelguards, Rear Right - Metal",              "Cost": "25",    "Space": "",	    "Weight": "20",    "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": -1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelhubs, Front Left - Plastic",              "Cost": "10",    "Space": "",	    "Weight": "4",     "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelhubs, Front Right - Plastic",             "Cost": "10",    "Space": "",	    "Weight": "4",     "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelhubs, Rear Left - Plastic",               "Cost": "10",    "Space": "",	    "Weight": "4",     "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelhubs, Rear Right - Plastic",              "Cost": "10",    "Space": "",	    "Weight": "4",     "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelhubs, Front Left - Metal",                "Cost": "25",    "Space": "",	    "Weight": "20",    "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelhubs, Front Right - Metal",               "Cost": "25",    "Space": "",	    "Weight": "20",    "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelhubs, Rear Left - Metal",                 "Cost": "25",    "Space": "",	    "Weight": "20",    "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Wheelhubs, Rear Right - Metal",                "Cost": "25",    "Space": "",	    "Weight": "20",    "DP": "",   "Notes": "Per point of armor, max wt 40lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "---Less Often Used Accessories---",            "Cost": "0",     "Space": "0",    "Weight": "0",     "DP": "",   "Notes": "", "Turret Size": -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "EWP Armor - Normal",                           "Cost": "10",    "Space": "",	    "Weight": "4",     "DP": "",   "Notes": "per point; 40 lb per pod max; need not match vehicle armor", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "EWP Armor - FP",                               "Cost": "20",    "Space": "",	    "Weight": "4",     "DP": "",   "Notes": "per point; 40 lb per pod max; need not match vehicle armor", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "EWP Armor - LR",                               "Cost": "11",    "Space": "",	    "Weight": "4.4",   "DP": "",   "Notes": "per point; 40 lb per pod max; need not match vehicle armor", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "EWP Armor - LRFP",                             "Cost": "25",    "Space": "",	    "Weight": "4.4",   "DP": "",   "Notes": "per point; 40 lb per pod max; need not match vehicle armor", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "EWP Armor - RP",                               "Cost": "20",    "Space": "",	    "Weight": "4",     "DP": "",   "Notes": "per point; 40 lb per pod max; need not match vehicle armor", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "EWP Armor - RPFP",                             "Cost": "40",    "Space": "",	    "Weight": "4",     "DP": "",   "Notes": "per point; 40 lb per pod max; need not match vehicle armor", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "EWP Armor - Metal",                            "Cost": "25",    "Space": "",	    "Weight": "20",    "DP": "",   "Notes": "per point; 40 lb per pod max; need not match vehicle armor", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "EWP Armor - LR Metal",                         "Cost": "27.5",  "Space": "",	    "Weight": "20",    "DP": "",   "Notes": "per point; 40 lb per pod max; need not match vehicle armor", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "External Weapons Pod - Four-space",            "Cost": "3000",  "Space": "-4",	"Weight": "600",   "DP": "",   "Notes": "Oversized vehicles only", "Turret Size":  4, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "External Weapons Pod - One-space",             "Cost": "500",   "Space": "-1",	"Weight": "150",   "DP": "",   "Notes": "", "Turret Size":  0, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "External Weapons Pod - Three-space",           "Cost": "2000",  "Space": "-3",	"Weight": "400",   "DP": "",   "Notes": "Campers and Vans only", "Turret Size":  3, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "External Weapons Pod - Two-space",             "Cost": "1000",  "Space":  "-2",	"Weight": "250",   "DP": "",   "Notes": "Mid-sized and larger bodies ", "Turret Size": 2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "External Weapons Pod Ejector",                 "Cost": "250",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Per pod", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Improved Super Charger Capacitors",            "Cost": "500",   "Space": "1",	"Weight": "75",    "DP": "1",  "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Infrared Sighting System (IR)",                "Cost": "4000",  "Space": "1",	"Weight": "100",   "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Heavy-duty Transmission",                      "Cost": "300",   "Space": "2",	"Weight": "300",   "DP": "",   "Notes": "Must select heavy or extra-heavy chassis.  Cars, Pickups, Vans and Campers only.", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Laser Battery",                                "Cost": "500",   "Space": "1",	"Weight": "100",   "DP": "1",  "Notes": "100 PU each; required to use lasers, radar, etc., with gas engines", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Laser Guidance Link Electronics",              "Cost": "500",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Required once per laser; (must also buy LGL tuning per round and LGL link to launcher(s))", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Laser Guidance tuning for Rocket",             "Cost": "200",   "Space": "", 	"Weight": "",      "DP": "",   "Notes": "Required for each guided round; (must also buy LGL Electronics and LGL link to launcher(s))", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Laser Guidance Link to Launcher",              "Cost": "50",    "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Required for ea. Launcher; (must also buy LGL tuning per round, and LGL Electronics)", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Laser Reactive Web",                           "Cost": "100",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Per armor Location", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Magazine Switch",                              "Cost": "250",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Nitrous Oxide",                                "Cost": "500",   "Space": "1",	"Weight": "20",    "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "No-Paint Windshield",                          "Cost": "1000",  "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Paint Clouds have no Effect", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Overdrive",                                    "Cost": "600",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Increases top speed 20 mph when activated; one perchase per vehicle", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Radio Detonator - receiver",                   "Cost": "50",    "Space": "",	    "Weight": "",      "DP": "",   "Notes": "per munition equipped", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Radio Detonator - sender",                     "Cost": "500",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Remote Control Guidance System - Reciever",    "Cost": "2000",  "Space": "",	    "Weight": "",      "DP": "",   "Notes": "AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Remote Control Guidance System - Transmitter", "Cost": "2000",  "Space": "3",	"Weight": "200",   "DP": "",   "Notes": "AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Retractable Wheelguards",                      "Cost": "250",   "Space": "1",	"Weight": "50",    "DP": "",   "Notes": "Per Pair + cost & wt of wheelguard itself", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Rocket Magazine",                              "Cost": "50",    "Space": "0",    "Weight": "15",    "DP": "",   "Notes": "Per spc of capacity (up to 3 per magazine)", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Rocket EWP - One-space",                       "Cost": "250",   "Space": "-1",	"Weight": "75",    "DP": "",   "Notes": "Mounts single-shot rockets only; may not be armored or magazine fed.", "Turret Size":  0, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Rocket EWP - Two-space",                       "Cost": "500",   "Space": "-2",	"Weight": "125",   "DP": "",   "Notes": "Mounts single-shot rockets only; may not be armored or magazine fed.", "Turret Size":  2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Rocket EWP - Three-space",                     "Cost": "1000",  "Space": "-3",	"Weight": "200",   "DP": "",   "Notes": "Mounts single-shot rockets only; may not be armored or magazine fed.", "Turret Size":  3, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Rocket EWP - Four-space",                      "Cost": "1500",  "Space": "-4",	"Weight": "300",   "DP": "",   "Notes": "Mounts single-shot rockets only; may not be armored or magazine fed.", "Turret Size":  4, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Rocket Platform - Large",                      "Cost": "150",   "Space": "-3",	"Weight": "200",   "DP": "",   "Notes": "", "Turret Size":  3, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Rocket Platform - Mini",                       "Cost": "75",    "Space": "-1",	"Weight": "50",    "DP": "",   "Notes": "", "Turret Size":  0, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Rocket Platform - Small",                      "Cost": "100",   "Space": "-2",	"Weight": "100",   "DP": "",   "Notes": "", "Turret Size":  2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Roll Cage",                                    "Cost": "900",   "Space": "1",	"Weight": "420",   "DP": "1",  "Notes": "Must be original equipment", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Rotary Magazine",                              "Cost": "500",   "Space": "",	    "Weight": "10",    "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Safety Seat",                                  "Cost": "500",   "Space": "",	    "Weight": "25",    "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Snow Tires",                                   "Cost": "600",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Cannot be used with Racing Slicks; one purchase per vehicle", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Snow Tires, Off-Road",                         "Cost": "300",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Cannot be used with Racing Slicks; one purchase per vehicle", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Sponson Turret Mount - 1 space",               "Cost": "750",   "Space": "0",	"Weight": "75",    "DP": "",   "Notes": "Uses 1spc GIVES 1 Spc for Weap.Compact +", "Turret Size": 1, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Sponson Turret Mount - 2 space",               "Cost": "1125",  "Space": "0",	"Weight": "100",   "DP": "",   "Notes": "Uses 2spc GIVES 2 Spc for Weap. Midsize +", "Turret Size": 2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Sponson Turret Mount - 3 space",               "Cost": "1875",  "Space": "-1",	"Weight": "150",   "DP": "",   "Notes": "Uses 2spc but GIVES 3 Spc for Weap. Camper +", "Turret Size": 3, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Sponson Turret Mount - 4 space",               "Cost": "2625",  "Space": "-2",	"Weight": "200",   "DP": "",   "Notes": "Uses 2spc but GIVES 4 Spc for Weap. Oversized Only", "Turret Size":  4, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Tinted Windows",                               "Cost": "500",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Tire Chains",                                  "Cost": "150",   "Space": "",	    "Weight": "5",     "DP": "",   "Notes": "One purchase per vehicle", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Turret - Four-space",                          "Cost": "3500",  "Space": "-2",	"Weight": "400",   "DP": "",   "Notes": "Uses 2spc but GIVES 4 Spc for Weap. Oversized ", "Turret Size": 4, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Turret - Pop-up - Zero-space",                 "Cost": "1750",  "Space": "1",	"Weight": "150",   "DP": "",   "Notes": "Uses 1spc For Targeting Laser Only.", "Turret Size":  0, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Turret - Pop-up - One-space",                  "Cost": "2000",  "Space": "0",	"Weight": "300",   "DP": "",   "Notes": "Uses 1spc GIVES 1 Spc for Weap. Compact+", "Turret Size":  1, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Turret - Pop-up - Two-space",                  "Cost": "2500",  "Space": "2",	"Weight": "350",   "DP": "",   "Notes": "Uses 4spc GIVES 2 Spc for Weap. Midsize +", "Turret Size":  2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Turret - Pop-up - Three-space",                "Cost": "3500",  "Space": "2",	"Weight": "450",   "DP": "",   "Notes": "Uses 5spc GIVES 3 Spc for Weap. Camper+", "Turret Size":  3, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Turret - Pop-up - Four-space",                 "Cost": "4500",  "Space": "2",	"Weight": "600",   "DP": "",   "Notes": "Uses 6spc GIVES 4 Spc for Weap. Oversized Only", "Turret Size":  4, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Universal mod for Turret, Cupola, Platform",   "Cost": "1000",  "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Per mount.  Allows vertical firing above 45 degrees (straight up)", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Universal mount for Cycle Turret Sidecar",     "Cost": "1000",  "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Weapon Concealment",                           "Cost": "250",   "Space": "",	    "Weight": "50",    "DP": "",   "Notes": "For 1 and 2 space weapons only.  See end of list for larger weapon concealment.", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Weapon Concealment - 3+ space weapons",        "Cost": "250",   "Space": "",	    "Weight": "50",    "DP": "",   "Notes": "Uses 1 space per weapon", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Weapon Timer",                                 "Cost": "350",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Airbag Restraints",                            "Cost": "200",   "Space": "",	    "Weight": "10",    "DP": "",   "Notes": "", "Turret Size": -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Amphibious Modifications",                     "Cost": "6000",  "Space": "2",	"Weight": "200",   "DP": "4",  "Notes": "Cars, and trikes only; AADA banned.", "Turret Size": -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Anti-radar Camo Netting",                      "Cost": "105",   "Space": "0.5",	"Weight": "60",    "DP": "",   "Notes": "per 0.5-inch covered; must specify terrain", "Turret Size": -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Anti-theft System",                            "Cost": "1000",  "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Plus cost and weight of linked dischargers.", "Turret Size": -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Armored Beer Refrigerator",                    "Cost": "250",   "Space": "2",	"Weight": "50",    "DP": "20", "Notes": "fireproof; AADA banned", "Turret Size": -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Armored Minifridge",                           "Cost": "100",   "Space": "1",	"Weight": "30",    "DP": "10", "Notes": "fireproof; AADA banned", "Turret Size": -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Armored Searchlight",                          "Cost": "500",   "Space": "1",	"Weight": "75",    "DP": "5",  "Notes": "AADA banned if used as damage sink", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Assault Ramp",                                 "Cost": "1000",  "Space": "1",	"Weight": "10",    "DP": "",   "Notes": "Vans only", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "ATAD - Central Logic Unit",                    "Cost": "4000",  "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Buy weapon sensors seperately; AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "ATAD - Sensor Package",                        "Cost": "1000",  "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Per weapon or set of linked weapons; must buy CLU; AADA banned.", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Autopilot",                                    "Cost": "9000",  "Space": "",	    "Weight": "50",    "DP": "",   "Notes": "AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Birdcatcher",                                  "Cost": "1000",  "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Destroyed with Power Plant", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Body Blades",                                  "Cost": "33",    "Space": "",	    "Weight": "15",    "DP": "",   "Notes": "$$/Wt Same as 3 pts armor", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Bollix",                                       "Cost": "5000",  "Space": "2",	"Weight": "200",   "DP": "1",  "Notes": "AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Brushcutter",                                  "Cost": "100",   "Space": "",	    "Weight": "20",    "DP": "",   "Notes": "Adds 2 hits to pedestrian damage; no hazard from small trees.", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Brushcutter - Retractable",                    "Cost": "250",   "Space": "1",	"Weight": "30",    "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Bulk Ammo Boxes",                              "Cost": "50",    "Space": "1",	"Weight": "10",    "DP": "5",  "Notes": "FireProof; AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Camouflage Netting",                           "Cost": "35",    "Space": "0.5",	"Weight": "20",    "DP": "",   "Notes": "per 0.5 inch square; specify terrain", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Car Top Carrier - 2 space",                    "Cost": "100",   "Space": "",	    "Weight": "50",    "DP": "",   "Notes": "armor at $5/2 / point", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Car Top Carrier - 4 space",                    "Cost": "200",   "Space": "",	    "Weight": "100",   "DP": "",   "Notes": "armor at $7/3 / point", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Car Top Carrier - 6 space",                    "Cost": "400",   "Space": "",	    "Weight": "150",   "DP": "",   "Notes": "armor at $11/6 / point", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cargo Safe",                                   "Cost": "22000", "Space": "15",	"Weight": "12000", "DP": "",   "Notes": "AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Compact Television (CTV)",                     "Cost": "700",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Computer Gunner",                              "Cost": "6000",  "Space": "",	    "Weight": "10",    "DP": "",   "Notes": " +1 to Hit; AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Computer Gunner/Autopilot Software",           "Cost": "2500",  "Space": "",	    "Weight": "",      "DP": "",   "Notes": " +1 to Hit OR +1 to HC; AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Computer Navigator",                           "Cost": "500",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Convertible Hardtop",                          "Cost": "1500",  "Space": "2",	"Weight": "50",    "DP": "",   "Notes": "See UACFH p.68 for restrictions; max 20 pts plastic armor (4 pts. metal)", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cupola - Three-space",                         "Cost": "3500",  "Space": "-1",	"Weight": "400",   "DP": "",   "Notes": "Uses 2 but gives 3 Weapon Spaces", "Turret Size":  3, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cupola - Four-space",                          "Cost": "5500",  "Space": "-2",	"Weight": "500",   "DP": "",   "Notes": "Uses 2 But gives 4 Weapon Spaces", "Turret Size":  4, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cuploa - Pop-up - Three-space",                "Cost": "4500",  "Space": "2",	"Weight": "600",   "DP": "",   "Notes": "Uses 5 but gives 3 Weapon Spaces.", "Turret Size":  3, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cupola - Pop-up - Four-space",                 "Cost": "6500 ", "Space": "2",	"Weight": "750",   "DP": "",   "Notes": "Uses 6 but gives 4 Weapon Spaces", "Turret Size":  4, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cycle Blades",                                 "Cost": "50",    "Space": "",     "Weight": "20",    "DP": "",   "Notes": "Adds 2 hits to pedestrian damage.  Destroyed in a roll.", "Turret Size":  -2, "Cycle Only": 1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cycle Blades - fake",                          "Cost": "20",    "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cycle Turret Sidecar - 1 space",               "Cost": "1530",  "Space": "-2",	"Weight": "-270",  "DP": "",   "Notes": "Max load 550#; 1 weapon space, 1 magazine space; includes first point of armor for 6 facings", "Turret Size":  -2, "Cycle Only": 1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cycle Turret Sidecar - 2 space",               "Cost": "2530",  "Space": "-3",	"Weight": "-320",  "DP": "",   "Notes": "Max load 800#; 2 weapon spaces, 1 magazine space; includes first point of armor for 6 facings", "Turret Size":  -2, "Cycle Only": 1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cycle Turret Sidecar Armor - 1 space",         "Cost": "5",     "Space": "",	    "Weight": "5",     "DP": "",   "Notes": "per point.  First point for all six faces included with sidecar.", "Turret Size":  -2, "Cycle Only": 1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cycle Turret Sidecar Armor - 2 space",         "Cost": "5",     "Space": "",	    "Weight": "6",     "DP": "",   "Notes": "per point.  First point for all six faces included with sidecar.", "Turret Size":  -2, "Cycle Only": 1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cycle Wheelhubs/guards - Plastic",             "Cost": "10",    "Space": "",	    "Weight": "2",     "DP": "",   "Notes": "Per point of armor, max wt 20lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": 1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cycle Wheelhubs/guards - MET",                 "Cost": "25",    "Space": "",	    "Weight": "10",    "DP": "",   "Notes": "Per point of armor, max wt 20lbs; must match vehicular armor type", "Turret Size":  -2, "Cycle Only": 1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cycle Windshell",                              "Cost": "500",   "Space": "",	    "Weight": "50",    "DP": "2",  "Notes": "Pair with spoiler for full effect!  Cannot be combined with sidecar", "Turret Size":  -2, "Cycle Only": 1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cycle Windshell Armor - Normal",               "Cost": "10",    "Space": "",	    "Weight": "5",     "DP": "",   "Notes": "per point; max 50 lbs", "Turret Size":  -2, "Cycle Only": 1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Cycle Windshell Armor - MET",                  "Cost": "25",    "Space": "",	    "Weight": "25",    "DP": "",   "Notes": "per point; max 50 lbs", "Turret Size":  -2, "Cycle Only": 1}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Deadman Sensor",                               "Cost": "100",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Deadman Switch",                               "Cost": "100",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Deluxe Galley",                                "Cost": "2000",  "Space": "8",	"Weight": "500",   "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Drag Chute - Normal",                          "Cost": "300",   "Space": "1",	"Weight": "20",    "DP": "1",  "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Drag Chute - FP",                              "Cost": "450",   "Space": "1",	"Weight": "20",    "DP": "1",  "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Ejection Seat",                                "Cost": "500",   "Space": "",	    "Weight": "100",   "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Ejection Seat - no chute or glider",           "Cost": "400",   "Space": "",	    "Weight": "100",   "DP": "",   "Notes": "User takes 3d+3 damage upon landing, preventable only by impact armor", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "ERIS Receiver",                                "Cost": "100",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Extra Driver Controls",                        "Cost": "1000",  "Space": "",	    "Weight": "50",    "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Fake Blades",                                  "Cost": "20",    "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Fake Passengers",                              "Cost": "50",    "Space": "1",	"Weight": "25",    "DP": "1",  "Notes": "AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Fake Ramplate",                                "Cost": "150",   "Space": "",	    "Weight": "70",    "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Fake Turret",                                  "Cost": "250",   "Space": "",	    "Weight": "50",    "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Fake Weapons",                                 "Cost": "100",   "Space": "",	    "Weight": "20",    "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Fake Wheelguards and Armored Hubs",            "Cost": "2",     "Space": "",	    "Weight": "1",     "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Galley",                                       "Cost": "750",   "Space": "2",	"Weight": "150",   "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Jettison Joinings",                            "Cost": "300",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Hang Gliders",                                 "Cost": "500",   "Space": "1",	"Weight": "60",    "DP": "",   "Notes": " 1 GE when carried", "Turret Size": -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Hazard Detector",                              "Cost": "500",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Identification Friend or Foe (IFF)",           "Cost": "200",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Kamibombs",                                    "Cost": "100",   "Space": "1",	"Weight": "100",   "DP": "2",  "Notes": "AADA banned; multiple spaces may be combined into one bomb.", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Laser Comm Array - Comm Laser",                "Cost": "1750",  "Space": "0",	"Weight": "125",   "DP": "",   "Notes": "put on weapons list; to hit 6, no damage, can be used as targeting laser", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Laser Comm Array - Comm Target Round",         "Cost": "200",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "per side equippped", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Laser Comm Array - Computer",                  "Cost": "3000",  "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Required to send or receive", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Life Raft",                                    "Cost": "500",   "Space": "",	    "Weight": "25",    "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Long-Distance Radio",                          "Cost": "600",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Long-Range Radar",                             "Cost": "10000", "Space": "1",	"Weight": "100",   "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Mini-Safe - Large",                            "Cost": "700",   "Space": "4",	"Weight": "150",   "DP": "",   "Notes": "AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Mini-Safe - Small",                            "Cost": "150",   "Space": "1",	"Weight": "20",    "DP": "",   "Notes": "AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Motion Compensator",                           "Cost": "0",     "Space": "",	    "Weight": "",      "DP": "",   "Notes": "$5*loaded wt. of weapon, 10% of weapon's unloaded wt.  Use Misc fields.", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Nuclear/Biological/Chemical Shielding (NBC)",  "Cost": "60000", "Space": "1",	"Weight": "50",    "DP": "2",  "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Oversized Vehicle Airfoils",                   "Cost": "1500",  "Space": "",	    "Weight": "150",   "DP": "4",  "Notes": "Per Pair", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Passenger Accomodations",                      "Cost": "500",   "Space": "2",	"Weight": "100",   "DP": "",   "Notes": "Per Passenger", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Personal Parachute",                           "Cost": "200",   "Space": "",	    "Weight": "20",    "DP": "4",  "Notes": "2 GE", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Pickup Racks",                                 "Cost": "150",   "Space": "",	    "Weight": "25",    "DP": "3",  "Notes": "Adds 8 cargo spaces; pickups only; AADA banned", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Pintle Mount, 1-space",                        "Cost": "150",   "Space": "",	    "Weight": "20",    "DP": "",   "Notes": "Mounts any one 1-space weapon", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Pintle Mount, 2-space",                        "Cost": "300",   "Space": "",	    "Weight": "40",    "DP": "",   "Notes": "Mounts any one 2-space weapon", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Portable Camera",                              "Cost": "400",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "1 GE", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Portable Earth Station",                       "Cost": "700",   "Space": "2",	"Weight": "150",   "DP": "1",  "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Portable Shop",                                "Cost": "4000",  "Space": "4",	"Weight": "300",   "DP": "8",  "Notes": "Four separate cases.", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Radar",                                        "Cost": "2500",  "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Radar Detector",                               "Cost": "300",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Radar Jammer",                                 "Cost": "3000",  "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Searchlight",                                  "Cost": "200",   "Space": "1",	"Weight": "50",    "DP": "1",  "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Semi-Trailer Emergency Plate",                 "Cost": "1500",  "Space": "2",	"Weight": "800",   "DP": "8",  "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Skid Stretchers",                              "Cost": "300",   "Space": "",	    "Weight": "25",    "DP": "2",  "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Sonar",                                        "Cost": "4000",  "Space": "1",	"Weight": "100",   "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Sound Enhancement",                            "Cost": "6000",  "Space": "1",	"Weight": "150",   "DP": "2",  "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Sound System",                                 "Cost": "1000",  "Space": "1",	"Weight": "100",   "DP": "2",  "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Spinal Mounting for Autocannon",               "Cost": "1500",  "Space": "1",	"Weight": "",      "DP": "",   "Notes": "Purchase Autocannon in Weapons Section", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Spinal Mounting for Anti-Tank Gun",            "Cost": "1000",  "Space": "1",	"Weight": "",      "DP": "",   "Notes": "Purchase ATG in Weapons Section", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Spinal Mounting for Blast Canon",              "Cost": "2000",  "Space": "1",	"Weight": "",      "DP": "",   "Notes": "Purchase Blast Cannon in Weapons Section", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Spinal Mounting for Heavy Recoilless Rifle",   "Cost": "2000",  "Space": "1",	"Weight": "",      "DP": "",   "Notes": "Purchase HRR in Weapons Section", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Spinal Mounting for Heavy VMG",                "Cost": "1500",  "Space": "1",	"Weight": "",      "DP": "",   "Notes": "Purchase HVMG in Weapons Section", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Spinal Mounting for Gatling Cannon",           "Cost": "2000",  "Space": "2",	"Weight": "",      "DP": "",   "Notes": "Purchase Gatling Cannon in Weapons Section", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Spinal Mounting for RFTG",                     "Cost": "2500",  "Space": "2",	"Weight": "",      "DP": "",   "Notes": "Purchase RFTG in Weapons Section", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Spinal Mounting for 75mm Tank Gun",            "Cost": "2000",  "Space": "2",	"Weight": "",      "DP": "",   "Notes": "Purchase 75mm Tank Gun in Weapons Section", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Spinal Mounting for Magnetic Cannon",          "Cost": "3000",  "Space": "2",	"Weight": "",      "DP": "",   "Notes": "Purchase Magnetic Cannon in Weapons Section", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Spinal Mounting for HD Flame Thrower",         "Cost": "750",   "Space": "1",	"Weight": "",      "DP": "",   "Notes": "Purchase HD Flame Thrower in Weapons Section", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Spinal Mounting for Military Flame Thrower",   "Cost": "1000",  "Space": "1",	"Weight": "",      "DP": "",   "Notes": "Purchase Military FT in Weapons Section", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Stealth- Cars",                                "Cost": "6000",  "Space": "1",	"Weight": "150",   "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Stealth - Cycles & Trikes",                    "Cost": "3000",  "Space": "1",	"Weight": "75",    "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "StealthKote Shield",                           "Cost": "110",   "Space": "0",	"Weight": "0",     "DP": "1",  "Notes": "Per armor facing.  StealthKoted shielding destroyed first when face damaged.", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Sunroof",                                      "Cost": "500",   "Space": "",	    "Weight": "25",    "DP": "",   "Notes": "", "Turret Size": 1, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Surge Protector",                              "Cost": "250",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Tow Bar",                                      "Cost": "500",   "Space": "",	    "Weight": "25",    "DP": "",   "Notes": "1 spc as cargo", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Truck Turbo",                                  "Cost": "2000",  "Space": "1",	"Weight": "50",    "DP": "",   "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Vehicular Camera",                             "Cost": "1500",  "Space": "0.5",	"Weight": "25",    "DP": "1",  "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Vehicular Computer",                           "Cost": "4000",  "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Same as targeting computer; also runs other applications.", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Vehicular Parachute",                          "Cost": "1500",  "Space": "3",	"Weight": "150",   "DP": "4",  "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Voice Control Software",                       "Cost": "200",   "Space": "",	    "Weight": "",      "DP": "",   "Notes": "Requires Autopilot or Vehicular Computer", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Waterproofed Weapons",                         "Cost": "0",     "Space": "",	    "Weight": "",      "DP": "",   "Notes": " +25% of unloaded weapon cost; use Misc field", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)
        entry_dict: dict = {"Accessory Name": "Winch",                                        "Cost": "500",   "Space": "1",	"Weight": "100",   "DP": "1",  "Notes": "", "Turret Size":  -2, "Cycle Only": 0}
        self.accessories_list.append(entry_dict)

    def get_targeting_computers_dictionaries(self):
        self.targeting_computers_list = []
        entry_dict: dict = {"Targeting Computer Name": "Targeting Computer Name", "Cost": "0",     "Space": "0",	"Weight": "0",   "DP": "",   "One Weapon": 0, "Bonus": 0, "Notes": "",   "Turret Size":  -2, "Cycle Only": 0}
        self.targeting_computers_list.append(entry_dict)
        entry_dict: dict = {"Targeting Computer Name": "Cyberlink",               "Cost": "16000", "Space": "1",	"Weight": "100", "DP": "",   "One Weapon": 1, "Bonus": 3, "Notes": "+3", "Turret Size":  -2, "Cycle Only": 0}
        self.targeting_computers_list.append(entry_dict)
        entry_dict: dict = {"Targeting Computer Name": "Hi-Res Computer",         "Cost": "4000",  "Space": "",  "Weight": "",    "DP": "",   "One Weapon": 0, "Bonus": 2, "Notes": "+2", "Turret Size":  -2, "Cycle Only": 0}
        self.targeting_computers_list.append(entry_dict)
        entry_dict: dict = {"Targeting Computer Name": "Hi-Res SWC (HRSWC)",      "Cost": "2500",  "Space": "",  "Weight": "",    "DP": "",   "One Weapon": 1, "Bonus": 2, "Notes": "+2", "Turret Size":  -2, "Cycle Only": 0}
        self.targeting_computers_list.append(entry_dict)
        entry_dict: dict = {"Targeting Computer Name": "Single-Weapon Computer",  "Cost": "500",   "Space": "",  "Weight": "",    "DP": "",   "One Weapon": 1, "Bonus": 1, "Notes": "+1", "Turret Size":  -2, "Cycle Only": 0}
        self.targeting_computers_list.append(entry_dict)
        entry_dict: dict = {"Targeting Computer Name": "Targeting Computer",      "Cost": "1000",  "Space": "",  "Weight": "",    "DP": "",   "One Weapon": 0, "Bonus": 1, "Notes": "+1", "Turret Size":  -2, "Cycle Only": 0}
        self.targeting_computers_list.append(entry_dict)

    def get_outer_armor_dictionaries(self):
        self.outer_armor_list = []
        entry_dict: dict = {"Outer Armor": "Outer Armor",                "Cost": "0",    "Weight": "0",   "Abbr": "None"}
        self.outer_armor_list.append(entry_dict)
        entry_dict: dict = {"Outer Armor": "Normal Plastic Outer Armor", "Cost": "1",    "Weight": "1",   "Abbr": "Normal"}
        self.outer_armor_list.append(entry_dict)
        entry_dict: dict = {"Outer Armor": "FP Plastic Outer Armor",     "Cost": "2",    "Weight": "1",   "Abbr": "	FP"}
        self.outer_armor_list.append(entry_dict)
        entry_dict: dict = {"Outer Armor": "LR Plastic Outer Armor",     "Cost": "1.1",  "Weight": "1.1", "Abbr": "LR"}
        self.outer_armor_list.append(entry_dict)
        entry_dict: dict = {"Outer Armor": "LRFP Plastic Outer Armor",   "Cost": "2.5",  "Weight": "1.1", "Abbr": "LRFP"}
        self.outer_armor_list.append(entry_dict)
        entry_dict: dict = {"Outer Armor": "RP Plastic Outer Armor",     "Cost": "2",    "Weight": "1",   "Abbr": "RP"}
        self.outer_armor_list.append(entry_dict)
        entry_dict: dict = {"Outer Armor": "RPFP Plastic Outer Armor",   "Cost": "4",    "Weight": "1",   "Abbr": "RPFP"}
        self.outer_armor_list.append(entry_dict)
        entry_dict: dict = {"Outer Armor": "MET Outer Armor",            "Cost": "2.5",  "Weight": "5",   "Abbr": "MET"}
        self.outer_armor_list.append(entry_dict)
        entry_dict: dict = {"Outer Armor": "LR MET Outer Armor",         "Cost": "2.75", "Weight": "5",   "Abbr": "LR MET"}
        self.outer_armor_list.append(entry_dict)

    def get_inner_armor_dictionaries(self):
        self.inner_armor_list = []
        entry_dict: dict = {"Inner Armor": "Inner Armor",                "Cost": "0",    "Weight": "0",   "Abbr": "None"}
        self.inner_armor_list.append(entry_dict)
        entry_dict: dict = {"Inner Armor": "Normal Plastic Inner Armor", "Cost": "1",    "Weight": "1",   "Abbr": "Normal"}
        self.inner_armor_list.append(entry_dict)
        entry_dict: dict = {"Inner Armor": "FP Plastic Inner Armor",     "Cost": "2",    "Weight": "1",   "Abbr": "	FP"}
        self.inner_armor_list.append(entry_dict)
        entry_dict: dict = {"Inner Armor": "LR Plastic Inner Armor",     "Cost": "1.1",  "Weight": "1.1", "Abbr": "LR"}
        self.inner_armor_list.append(entry_dict)
        entry_dict: dict = {"Inner Armor": "LRFP Plastic Inner Armor",   "Cost": "2.5",  "Weight": "1.1", "Abbr": "LRFP"}
        self.inner_armor_list.append(entry_dict)
        entry_dict: dict = {"Inner Armor": "RP Plastic Inner Armor",     "Cost": "2",    "Weight": "1",   "Abbr": "RP"}
        self.inner_armor_list.append(entry_dict)
        entry_dict: dict = {"Inner Armor": "RPFP Plastic Inner Armor",   "Cost": "4",    "Weight": "1",   "Abbr": "RPFP"}
        self.inner_armor_list.append(entry_dict)
        entry_dict: dict = {"Inner Armor": "MET Inner Armor",            "Cost": "2.5",  "Weight": "5",   "Abbr": "MET"}
        self.inner_armor_list.append(entry_dict)
        entry_dict: dict = {"Inner Armor": "LR MET Inner Armor",         "Cost": "2.75", "Weight": "5",   "Abbr": "LR MET"}
        self.inner_armor_list.append(entry_dict)

    def get_outer_armor_options(self):
        options: list = []
        for entry in self.outer_armor_list:
            outer_armor_name: str = entry.get("Outer Armor")
            options.append(outer_armor_name)
        return options

    def get_inner_armor_options(self):
        options: list = []
        for entry in self.inner_armor_list:
            inner_armor_name: str = entry.get("Inner Armor")
            options.append(inner_armor_name)
        return options

    def launch_it(self):
        self.root.mainloop()

    def get_weapon_options_alt(self) -> list:
        """ This will be a comma delimited list of every single selectable weapon in the weapons list.
            This won't be pretty."""
        options = ["Weapon",
                   "SMALL BORE WEAPONS",
                   "LARGE BORE WEAPONS",
                   "GRENADE LAUNCHERS",
                   "GRENADE AMMO",
                   "ROCKETS",
                   "ENERGY WEAPONS",
                   "FLAMETHROWERS",
                   "DROPPED GASSES",
                   "DROPPED LIQUIDS",
                   "DROPPED SOLIDS",
                   "MINEDROPPERS",
                   "DISCHARGERS"]
        return options
    
    def on_select_sub_weapon_unified(self, row_number: int, *args):
        """
        Runs automatically whenever a sub-weapon item is picked.
        Calculates cost, weight, and spaces for this row and updates the screen labels.
        """
        if getattr(self, 'is_loading', False):
            return


        # 1. Safely retrieve the selected sub-weapon name string
        # We look it up from the array we built earlier
        if row_number <= len(self.sub_weapon_dropdown_string_vars):
            selected_weapon = self.sub_weapon_dropdown_string_vars[row_number - 1].get()
        else:
            return

        # Get the category type to obtain the sub weapon data dictionary, from there once we know the selected weapon, get the weapon stats
        try: category_name = self.weapon_dropdown_string_vars[row_number -1].get() 
        except (IndexError, ValueError, tk.TclError): return #This is a systemic failure

        weapon_sub_list = self.get_weapon_sub_list(category=category_name)

        # 2. Grab current quantities from the tracking string variables
        try: qty = self.to_int(self.weapon_qty_string_vars[row_number - 1].get())
        except (IndexError, ValueError, tk.TclError): qty = 0
    
        try: ammo_qty = self.to_int(self.weapon_ammo_qty_string_vars[row_number - 1].get())
        except (IndexError, ValueError, tk.TclError): ammo_qty = 0
    
        try: extra_mags = self.to_int(self.weapon_extra_mag_qty_string_vars[row_number - 1].get())
        except (IndexError, ValueError, tk.TclError): extra_mags = 0
    
        # 3. FETCH WEAPON BASE STATS FROM YOUR DATABASE
        # (Replace 'self.get_weapon_base_stats' with your actual dictionary/database lookup function)

        weapon_stats = next((entry for entry in weapon_sub_list if entry["Drop-Down Name"] == selected_weapon), None)

        #entry_dict: dict = {
        # 'Weapon Name': 'Light Machine Gun',                 
        # 'Drop-Down Name': 'Light Machine Gun - Reg.',                          
        # 'Ammo Type': 'Reg',                         
        # 'Abbv': 'LMG',                         
        # 'Effect': 'Area',                
        # 'To-Hit': '7',      
        # 'Dam': '1D-1',               
        # 'DP': '2',  
        # 'Cost': '850',    
        # 'Weight': '100',  
        # 'Space': '1 ',           
        # 'Shots': '20', 
        # 'Shot Cost': '20',    
        # 'Shot Weight': '2.5'   ,
        # 'Loaded Cost': '1250',   
        # 'Loaded Weight': '150',  
        # 'Mag Cost': '450',   
        # 'Mag Weight': '65'}

        if not weapon_stats:
            # Fallback to zero if the item name isn't found
            weapon_stats = {"Cost": 0, "Weight": 0, "Space": 0.0, "Shot Cost": 0, "Shot Weight": 0, "DP": 0, "To-Hit": 0, "Dam": 0}
    
        # 4. MATH ENGINE CALCULATIONS
        # Cost = (Base Weapon Cost * Qty) + (Ammo Cost * Ammo Qty) + (Extra Mag Costs, etc.)
        # to_float, not float: before a weapon is picked the row matches a placeholder entry whose stats are "" -- treat those as 0
        total_cost = int(res) if (res := (self.to_float(weapon_stats["Cost"]) * qty) + (self.to_float(weapon_stats["Shot Cost"]) * ammo_qty) + 50 * extra_mags).is_integer() else round(res, 2)

        total_weight = int(w_res) if (w_res := (self.to_float(weapon_stats["Weight"]) * qty) + (self.to_float(weapon_stats["Shot Weight"]) * ammo_qty) + 15 * extra_mags).is_integer() else round(w_res, 2)

        total_space = int(s_res) if (s_res := self.to_float(weapon_stats["Space"]) * qty + extra_mags).is_integer() else round(s_res, 2)

        dp_str = weapon_stats["DP"]
        to_hit_str = weapon_stats["To-Hit"]
        damage_str = weapon_stats["Dam"]
    
        # 5. REWRITE THE ROW LABELS ON SCREEN (Breaking the $0 loop!)
        if row_number <= len(self.weapon_cost_label_objects):
            cost_lbl = self.weapon_cost_label_objects[row_number - 1]
            cost_lbl.config(text=f"{total_cost}")

        if row_number <= len(self.weapon_weight_label_objects):
            weight_lbl = self.weapon_weight_label_objects[row_number - 1]
            weight_lbl.config(text=f"{total_weight}")

        if row_number <= len(self.weapon_spaces_label_objects):
            space_lbl = self.weapon_spaces_label_objects[row_number - 1]
            space_lbl.config(text=f"{total_space}")

        if row_number <= len(self.weapon_dp_label_objects):
            dp_lbl = self.weapon_dp_label_objects[row_number - 1]
            dp_lbl.config(text=f"{dp_str}")

        if row_number <= len(self.weapon_to_hit_label_objects):
            to_hit_lbl = self.weapon_to_hit_label_objects[row_number - 1]
            to_hit_lbl.config(text=f"{to_hit_str}")

        if row_number <= len(self.weapon_damage_label_objects):
            dam_lbl = self.weapon_damage_label_objects[row_number - 1]
            dam_lbl.config(text=f"{damage_str}")

        # 6. TRIGGER THE GLOBAL RECALCULATE ENGINE FOR VEHICLE TOTALS
        if hasattr(self, 'recalculate'):
            self.recalculate()

    def on_weapon_category_changed(self, selected_category, row_number, cluster_frame):
        """
        Triggers when the first tier dropdown updates.
        Clears the old sub-weapon options and dynamically repopulates the new subset
        directly beneath the Category selector without touching the Category menu.
        """
        # 1. Fetch filtered weapons array passing selection context
        filtered_weapons = self.get_weapon_sub_list(selected_category)
        if not filtered_weapons:
            filtered_weapons = [{"Drop-Down Name": "No items available"}]
    
        weapon_name_list = []
        for entry in filtered_weapons:
            weapon_name_list.append(entry.get("Drop-Down Name"))
    
        # 2. Calculate the row coordinates matching your tactical row setup
        row_top = 2 + ((row_number - 1) * 2)
        row_bottom = row_top + 1
    
        # 3. Setup the text tracking variable for the sub-selection
        default_val = weapon_name_list[0] if weapon_name_list else "Select Weapon"
        sub_weapon_var = tk.StringVar(value=default_val)
        
        # 4. Clean up old sub-dropdown widgets tracking your weapon objects safely
        # FIX: Check self.sub_weapon_dropdown_objects to leave the category menu alone!
        if row_number <= len(self.sub_weapon_dropdown_objects):
            old_widget = self.sub_weapon_dropdown_objects[row_number - 1]
            if old_widget is not None:
                try:
                    old_widget.grid_forget()
                    old_widget.destroy()
                except Exception:
                    pass
    
        # Track or replace the sub-weapon string tracking variable cleanly by index slot
        if row_number <= len(self.sub_weapon_dropdown_string_vars):
            self.sub_weapon_dropdown_string_vars[row_number - 1] = sub_weapon_var
        else:
            self.sub_weapon_dropdown_string_vars.append(sub_weapon_var)
            
        # 5. Generate the new sub-options selector menu 
        new_dropdown = ttk.OptionMenu(cluster_frame, sub_weapon_var, default_val, *weapon_name_list)
        new_dropdown.grid(row=row_bottom, column=self.grid_col_item, sticky="w")
    
        # FIX: Store or replace the widget reference in the dedicated sub-weapon array
        if row_number <= len(self.sub_weapon_dropdown_objects):
            self.sub_weapon_dropdown_objects[row_number - 1] = new_dropdown
        else:
            self.sub_weapon_dropdown_objects.append(new_dropdown)
    
        # 6. Securely trace variable tracking updates
        sub_weapon_var.trace_add(
            "write", 
            lambda *args, r=row_number: (
                self.on_select_sub_weapon_unified(r)
                if (getattr(self, 'is_loading', False) is False) else None
            )
        )

    def on_button_sub_weapon_qty_unified(self, row_number: int, direction: str):
        """
        Handles up/down arrow button clicks for weapon quantities across all rows.
        """
        var_name = self.weapon_qty_string_vars[row_number-1]
            
        try:
            var_value_str = var_name.get()
            current_val = int(var_value_str)
        except (ValueError, tk.TclError):
            current_val = 0

        new_val = current_val + 1 if direction == "up" else max(0, current_val - 1)
        var_name.set(str(new_val))
        if hasattr(self, "on_select_sub_weapon_unified"): 
            self.on_select_sub_weapon_unified(row_number=row_number)        

    def on_button_extra_mags_unified(self, row_number: int, direction: str):
        """
        Handles up/down arrow button clicks for extra magazine counts across all rows.
        """
        var_name = self.weapon_extra_mag_qty_string_vars[row_number - 1]
        try:
            var_value_str = var_name.get()
            current_val = int(var_value_str)
        except (ValueError, tk.TclError):
            current_val = 0

        new_val = current_val + 1 if direction == "up" else max(0, current_val - 1)
        var_name.set(str(new_val))
        if hasattr(self, "on_select_sub_weapon_unified"): 
            self.on_select_sub_weapon_unified(row_number=row_number)        
      
    def on_button_ammo_qty_unified(self, row_number: int, direction: str):
        """
        Handles up/down arrow button clicks for ammunition quantities across all rows.
        Forces instant math recalculations for costs and weights.
        """
        var_name = self.weapon_ammo_qty_string_vars[row_number-1]
            
        try:
            var_value_str = var_name.get()
            current_val = int(var_value_str)
        except (ValueError, tk.TclError):
            current_val = 0

        new_val = current_val + 1 if direction == "up" else max(0, current_val - 1)
        var_name.set(str(new_val))
        if hasattr(self, "on_select_sub_weapon_unified"): 
            self.on_select_sub_weapon_unified(row_number=row_number)        

    def on_update_extra_mags_qty_unified(self, row_number: int):
        """
        Passes extra magazine trace writes straight through to our main calculation method.
        """
        self.on_select_sub_weapon_unified(row_number)

    def get_weapon_sub_list(self, category: str) -> list:
        output_list: list = []
        if category == "SMALL BORE WEAPONS":
            output_list = getattr(self, "weapons_small_bore_list", None)
        elif category == "LARGE BORE WEAPONS":
            output_list = getattr(self, "weapons_large_bore_list", None)
        elif category == "GRENADE LAUNCHERS":
            output_list = getattr(self, "weapons_grenade_launchers_list", None)
        elif category == "GRENADE AMMO":
            output_list = getattr(self, "weapons_grenade_ammo_list", None)
        elif category == "ROCKETS":
            output_list = getattr(self, "weapons_rockets_list", None)
        elif category == "ENERGY WEAPONS":
            output_list = getattr(self, "weapons_energy_list", None)
        elif category == "FLAMETHROWERS":
            output_list = getattr(self, "weapons_flamethrower_list", None)
        elif category == "DROPPED GASSES":
            output_list = getattr(self, "weapons_dropped_gas_list", None)
        elif category == "DROPPED LIQUIDS":
            output_list = getattr(self, "weapons_dropped_liquid_list", None)
        elif category == "DROPPED SOLIDS":
            output_list = getattr(self, "weapons_dropped_solid_list", None)
        elif category == "MINEDROPPERS":
            output_list = getattr(self, "weapons_minedroppers_list", None)
        elif category == "DISCHARGERS":
            output_list = getattr(self, "weapons_dischargers_list", None)
        return output_list

    def get_weapon_abbv(self, category: str, drop_down_name: str) -> str:
        """Return the 'Abbv' of the weapon with this Drop-Down Name in this category, or "" if none matches."""
        for entry in self.get_weapon_sub_list(category) or []:
            if entry.get("Drop-Down Name") == drop_down_name:
                return entry.get("Abbv", "")
        return ""

    def get_weapon_dictionaries_alt(self):
        """ This will be a comma delimited list of every single selectable weapon in the weapons list.
            This won't be even prettier."""
        self.weapons_small_bore_list = []
        self.weapons_large_bore_list = []
        self.weapons_grenade_launchers_list = []
        self.weapons_grenade_ammo_list = []
        self.weapons_rockets_list = []
        self.weapons_missiles_list = []
        self.weapons_energy_list = []
        self.weapons_flamethrower_list = []
        self.weapons_dropped_gas_list = []
        self.weapons_dropped_liquid_list = []
        self.weapons_dropped_solid_list = []
        self.weapons_minedroppers_list = []
        self.weapons_dischargers_list = []
        entry_dict: dict = {'Weapon Name': '',                                  'Drop-Down Name': 'SMALL BORE WEAPONS',                                'Ammo Type': '',                            'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '0',      'Weight': '0',     'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Machine Gun',                 'Drop-Down Name': 'Light Machine Gun - Reg.',                          'Ammo Type': 'Reg',                         'Abbv': 'LMG',                         'Effect': 'Area',                'To-Hit': '7',      'Dam': '1D-1',               'DP': '2',  'Cost': '850',    'Weight': '100',  'Space': '1 ',           'Shots': '20', 'Shot Cost': '20',    'Shot Weight': '2.5'   ,'Loaded Cost': '1250',   'Loaded Weight': '150',  'Mag Cost': '450',   'Mag Weight': '65'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Machine Gun',                 'Drop-Down Name': 'Light Machine Gun - HD Ammo',                       'Ammo Type': 'HD Ammo',                     'Abbv': 'LGM w/HD',                    'Effect': 'Area',                'To-Hit': '7',      'Dam': '1D',                 'DP': '2',  'Cost': '850',    'Weight': '100',  'Space': '1 ',           'Shots': '20', 'Shot Cost': '40',    'Shot Weight': '5'     ,'Loaded Cost': '1650',   'Loaded Weight': '200',  'Mag Cost': '850',   'Mag Weight': '115'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Machine Gun',                 'Drop-Down Name': 'Light Machine Gun - Incendiary',                    'Ammo Type': 'Incedenary',                  'Abbv': 'LGM w/inc',                   'Effect': 'Area',                'To-Hit': '7',      'Dam': '1D-1* (2/1)',        'DP': '2',  'Cost': '850',    'Weight': '100',  'Space': '1 ',           'Shots': '20', 'Shot Cost': '30',    'Shot Weight': '2.5'   ,'Loaded Cost': '1450',   'Loaded Weight': '150',  'Mag Cost': '650',   'Mag Weight': '65'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Machine Gun',                 'Drop-Down Name': 'Light Machine Gun - Anti-Pers.',                    'Ammo Type': 'Anti-Personnel',              'Abbv': 'LGM w/Anti',                  'Effect': 'Area',                'To-Hit': '7',      'Dam': '1D-1*',              'DP': '2',  'Cost': '850',    'Weight': '100',  'Space': '1 ',           'Shots': '20', 'Shot Cost': '100',   'Shot Weight': '2.5'   ,'Loaded Cost': '2850',   'Loaded Weight': '150',  'Mag Cost': '2050',  'Mag Weight': '65'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Machine Gun',                 'Drop-Down Name': 'Light Machine Gun - Explosive',                     'Ammo Type': 'Explosive',                   'Abbv': 'LGM w/Exp',                   'Effect': '1/2 inch Radius',     'To-Hit': '7',      'Dam': '1D-1',               'DP': '2',  'Cost': '850',    'Weight': '100',  'Space': '1 ',           'Shots': '20', 'Shot Cost': '40',    'Shot Weight': '5'     ,'Loaded Cost': '1650',   'Loaded Weight': '200',  'Mag Cost': '850',   'Mag Weight': '115'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Machine Gun',                       'Drop-Down Name': 'Machine Gun - Reg',                                 'Ammo Type': 'Reg',                         'Abbv': 'MG',                          'Effect': 'Area',                'To-Hit': '7',      'Dam': '1D',                 'DP': '3',  'Cost': '1000',   'Weight': '150',  'Space': '1',            'Shots': '20', 'Shot Cost': '25',    'Shot Weight': '2.5'   ,'Loaded Cost': '1500',   'Loaded Weight': '200',  'Mag Cost': '550',   'Mag Weight': '65'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Machine Gun',                       'Drop-Down Name': 'Machine Gun - HD Ammo',                             'Ammo Type': 'HD Ammo',                     'Abbv': 'MG W/HD',                     'Effect': 'Area',                'To-Hit': '7',      'Dam': '1D+1',               'DP': '3',  'Cost': '1000',   'Weight': '150',  'Space': '1',            'Shots': '20', 'Shot Cost': '50',    'Shot Weight': '5'     ,'Loaded Cost': '2000',   'Loaded Weight': '250',  'Mag Cost': '1050',  'Mag Weight': '115'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Machine Gun',                       'Drop-Down Name': 'Machine Gun - Incendiary',                          'Ammo Type': 'Incedenary',                  'Abbv': 'MG w/INC',                    'Effect': 'Area',                'To-Hit': '7',      'Dam': '1D (2/1)',           'DP': '3',  'Cost': '1000',   'Weight': '150',  'Space': '1',            'Shots': '20', 'Shot Cost': '38',    'Shot Weight': '2.5'   ,'Loaded Cost': '1750',   'Loaded Weight': '200',  'Mag Cost': '800',   'Mag Weight': '65'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Machine Gun',                       'Drop-Down Name': 'Machine Gun - Anti-Personnel',                      'Ammo Type': 'Anti-Personnel',              'Abbv': 'MG w/AP',                     'Effect': 'Area',                'To-Hit': '7',      'Dam': '1D',                 'DP': '3',  'Cost': '1000',   'Weight': '150',  'Space': '1',            'Shots': '20', 'Shot Cost': '125',   'Shot Weight': '2.5'   ,'Loaded Cost': '3500',   'Loaded Weight': '200',  'Mag Cost': '2550',  'Mag Weight': '65'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Machine Gun',                       'Drop-Down Name': 'Machine Gun - Explosive',                           'Ammo Type': 'Explosive',                   'Abbv': 'MG w/Exp',                    'Effect': '1/2 inch Radius',     'To-Hit': '7',      'Dam': '1D',                 'DP': '3',  'Cost': '1000',   'Weight': '150',  'Space': '1',            'Shots': '20', 'Shot Cost': '50',    'Shot Weight': '5'     ,'Loaded Cost': '2000',   'Loaded Weight': '250',  'Mag Cost': '1050',  'Mag Weight': '115'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Machine Gun',                 'Drop-Down Name': 'Heavy Machine Gun - Reg',                           'Ammo Type': 'Reg',                         'Abbv': 'HMG',                         'Effect': 'Area',                'To-Hit': '7',      'Dam': '2D-2',               'DP': '4',  'Cost': '1500',   'Weight': '250',  'Space': '1',            'Shots': '20', 'Shot Cost': '50',    'Shot Weight': '5'     ,'Loaded Cost': '2500',   'Loaded Weight': '350',  'Mag Cost': '1050',  'Mag Weight': '115'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Machine Gun',                 'Drop-Down Name': 'Heavy Machine Gun - HD Ammo',                       'Ammo Type': 'HD Ammo',                     'Abbv': 'HMG w/HD',                    'Effect': 'Area',                'To-Hit': '7',      'Dam': '2D',                 'DP': '4',  'Cost': '1500',   'Weight': '250',  'Space': '1',            'Shots': '20', 'Shot Cost': '100',   'Shot Weight': '10'    ,'Loaded Cost': '3500',   'Loaded Weight': '400',  'Mag Cost': '2050',  'Mag Weight': '215'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Machine Gun',                 'Drop-Down Name': 'Heavy Machine Gun - Incendiary',                    'Ammo Type': 'Incendiary',                  'Abbv': 'HMG w/Inc',                   'Effect': 'Area',                'To-Hit': '7',      'Dam': '2D-2* (2/1)',        'DP': '4',  'Cost': '1500',   'Weight': '250',  'Space': '1',            'Shots': '20', 'Shot Cost': '75',    'Shot Weight': '5'     ,'Loaded Cost': '3000',   'Loaded Weight': '300',  'Mag Cost': '1550',  'Mag Weight': '115'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Machine Gun',                 'Drop-Down Name': 'Heavy Machine Gun - Anti-Personnel',                'Ammo Type': 'Anti-Personnel',              'Abbv': 'HMG w/AP',                    'Effect': 'Area',                'To-Hit': '7',      'Dam': '2D-2*',              'DP': '4',  'Cost': '1500',   'Weight': '250',  'Space': '1',            'Shots': '20', 'Shot Cost': '250',   'Shot Weight': '5'     ,'Loaded Cost': '6500',   'Loaded Weight': '300',  'Mag Cost': '5050',  'Mag Weight': '115'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Machine Gun',                 'Drop-Down Name': 'Heavy Machine Gun - Explosive',                     'Ammo Type': 'Explosive',                   'Abbv': 'HMG w/EXP',                   'Effect': '1/2 inch Radius',     'To-Hit': '7',      'Dam': '2D-2',               'DP': '4',  'Cost': '1500',   'Weight': '250',  'Space': '1',            'Shots': '20', 'Shot Cost': '100',   'Shot Weight': '10'    ,'Loaded Cost': '3500',   'Loaded Weight': '400',  'Mag Cost': '2050',  'Mag Weight': '215'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Vulcan MG',                         'Drop-Down Name': 'Vulcan MG - Reg',                                   'Ammo Type': 'Reg',                         'Abbv': 'VMG',                         'Effect': 'Area',                'To-Hit': '6',      'Dam': '2D',                 'DP': '3',  'Cost': '2000',   'Weight': '350',  'Space': '2',            'Shots': '20', 'Shot Cost': '35',    'Shot Weight': '5'     ,'Loaded Cost': '2700',   'Loaded Weight': '450',  'Mag Cost': '750',   'Mag Weight': '115'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Vulcan MG',                         'Drop-Down Name': 'Vulcan MG - HD',                                    'Ammo Type': 'HD',                          'Abbv': 'VMG w/HD',                    'Effect': 'Area',                'To-Hit': '6',      'Dam': '2D+2',               'DP': '3',  'Cost': '2000',   'Weight': '350',  'Space': '2',            'Shots': '20', 'Shot Cost': '70',    'Shot Weight': '10'    ,'Loaded Cost': '3400',   'Loaded Weight': '550',  'Mag Cost': '1450',  'Mag Weight': '215'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Vulcan MG',                         'Drop-Down Name': 'Vulcan MG - Incendiary',                            'Ammo Type': 'Incendiary',                  'Abbv': 'VMG w/INC',                   'Effect': 'Area',                'To-Hit': '6',      'Dam': '2D (2/1)',           'DP': '3',  'Cost': '2000',   'Weight': '350',  'Space': '2',            'Shots': '20', 'Shot Cost': '53',    'Shot Weight': '5'     ,'Loaded Cost': '3050',   'Loaded Weight': '450',  'Mag Cost': '1100',  'Mag Weight': '115'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Vulcan MG',                         'Drop-Down Name': 'Vulcan MG - Antipersonnel',                         'Ammo Type': 'Antipersonnel',               'Abbv': 'VMG w/AP',                    'Effect': 'Area',                'To-Hit': '6',      'Dam': '2D',                 'DP': '3',  'Cost': '2000',   'Weight': '350',  'Space': '2',            'Shots': '20', 'Shot Cost': '175',   'Shot Weight': '5'     ,'Loaded Cost': '5500',   'Loaded Weight': '450',  'Mag Cost': '3550',  'Mag Weight': '115'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Vulcan MG',                         'Drop-Down Name': 'Vulcan MG - Explosive',                             'Ammo Type': 'Explosive',                   'Abbv': 'VMG w/EXP',                   'Effect': '1/4" Radius',         'To-Hit': '6',      'Dam': '2D',                 'DP': '3',  'Cost': '2000',   'Weight': '350',  'Space': '2',            'Shots': '20', 'Shot Cost': '70',    'Shot Weight': '10'    ,'Loaded Cost': '3400',   'Loaded Weight': '550',  'Mag Cost': '1450',  'Mag Weight': '215'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Vulcan Machine Gun',          'Drop-Down Name': 'Heavy Vulcan Machine Gun - Reg',                    'Ammo Type': 'Reg',                         'Abbv': 'HVMG',                        'Effect': 'Area',                'To-Hit': '6',      'Dam': '4D',                 'DP': '5',  'Cost': '7000',   'Weight': '650',  'Space': '3',            'Shots': '10', 'Shot Cost': '75',    'Shot Weight': '15'    ,'Loaded Cost': '7750',   'Loaded Weight': '800',  'Mag Cost': '800',   'Mag Weight': '165'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Vulcan Machine Gun',          'Drop-Down Name': 'Heavy Vulcan Machine Gun - HD Ammo',                'Ammo Type': 'HD',                          'Abbv': 'HVMG w/HD',                   'Effect': 'Area',                'To-Hit': '6',      'Dam': '4D+4',               'DP': '5',  'Cost': '7000',   'Weight': '650',  'Space': '3',            'Shots': '10', 'Shot Cost': '150',   'Shot Weight': '30'    ,'Loaded Cost': '8500',   'Loaded Weight': '950',  'Mag Cost': '1550',  'Mag Weight': '315'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Vulcan Machine Gun',          'Drop-Down Name': 'Heavy Vulcan Machine Gun - Incendiary',             'Ammo Type': 'Incendiary',                  'Abbv': 'HVMG w/INC',                  'Effect': 'Area',                'To-Hit': '6',      'Dam': '4D* (2/1)',          'DP': '5',  'Cost': '7000',   'Weight': '650',  'Space': '3',            'Shots': '10', 'Shot Cost': '113',   'Shot Weight': '15'    ,'Loaded Cost': '8125',   'Loaded Weight': '800',  'Mag Cost': '1175',  'Mag Weight': '165'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Vulcan Machine Gun',          'Drop-Down Name': 'Heavy Vulcan Machine Gun - Anti-Personnel',         'Ammo Type': 'Antipersonnel',               'Abbv': 'HVMG w/AP',                   'Effect': 'Area',                'To-Hit': '6',      'Dam': '4D*',                'DP': '5',  'Cost': '7000',   'Weight': '650',  'Space': '3',            'Shots': '10', 'Shot Cost': '375',   'Shot Weight': '15'    ,'Loaded Cost': '8125',   'Loaded Weight': '800',  'Mag Cost': '1175',  'Mag Weight': '165'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Vulcan Machine Gun',          'Drop-Down Name': 'Heavy Vulcan Machine Gun - Explosive',              'Ammo Type': 'Explosive',                   'Abbv': 'HVMG w/EXP',                  'Effect': '1/2 inch Radius',     'To-Hit': '6',      'Dam': '4D',                 'DP': '5',  'Cost': '7000',   'Weight': '650',  'Space': '3',            'Shots': '10', 'Shot Cost': '150',   'Shot Weight': '30'    ,'Loaded Cost': '8500',   'Loaded Weight': '950',  'Mag Cost': '1550',  'Mag Weight': '315'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Flechette Gun',                     'Drop-Down Name': 'Flechette Gun',                                     'Ammo Type': 'Normal',                      'Abbv': 'FG',                          'Effect': 'Area',                'To-Hit': '6',      'Dam': '1D+1',               'DP': '2',  'Cost': '700',    'Weight': '100',  'Space': '1',            'Shots': '20', 'Shot Cost': '10',    'Shot Weight': '2.5'   ,'Loaded Cost': '900',    'Loaded Weight': '150',  'Mag Cost': '250',   'Mag Weight': '65'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Vehicular Shotgun',                 'Drop-Down Name': 'Vehicular Shotgun',                                 'Ammo Type': 'Normal',                      'Abbv': 'VS',                          'Effect': 'Area',                'To-Hit': '6',      'Dam': '2 Hits',             'DP': '2',  'Cost': '950',    'Weight': '90',   'Space': '1',            'Shots': '10', 'Shot Cost': '5',     'Shot Weight': '1'     ,'Loaded Cost': '1000',   'Loaded Weight': '100',  'Mag Cost': '100',   'Mag Weight': '25'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Gauss Gun',                         'Drop-Down Name': 'Gauss Gun',                                         'Ammo Type': 'Normal',                      'Abbv': 'GG',                          'Effect': 'Area',                'To-Hit': '6',      'Dam': '3D',                 'DP': '3',  'Cost': '10000',  'Weight': '300',  'Space': '2',            'Shots': '10', 'Shot Cost': '50',    'Shot Weight': '10'    ,'Loaded Cost': '10500',  'Loaded Weight': '400',  'Mag Cost': '550',   'Mag Weight': '115'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Recoiless Rifle',                   'Drop-Down Name': 'Recoiless Rifle',                                   'Ammo Type': 'Normal',                      'Abbv': 'RR',                          'Effect': '2 inch Radius',       'To-Hit': '7',      'Dam': '2D',                 'DP': '4',  'Cost': '1500',   'Weight': '300',  'Space': '2',            'Shots': '10', 'Shot Cost': '35',    'Shot Weight': '5'     ,'Loaded Cost': '1850',   'Loaded Weight': '350',  'Mag Cost': '400',   'Mag Weight': '65'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Recoiless Rifle',                   'Drop-Down Name': 'Recoiless Rifle - HEAT',                            'Ammo Type': 'HEAT',                        'Abbv': 'RR w/HEAT',                   'Effect': '2 inch Radius',       'To-Hit': '7',      'Dam': '2D+2',               'DP': '4',  'Cost': '1500',   'Weight': '300',  'Space': '2',            'Shots': '10', 'Shot Cost': '53',    'Shot Weight': '5'     ,'Loaded Cost': '2025',   'Loaded Weight': '350',  'Mag Cost': '575',   'Mag Weight': '65'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Recoiless Rifle',                   'Drop-Down Name': 'Recoiless Rifle - HESH',                            'Ammo Type': 'HESH',                        'Abbv': 'RR w/HESH',                   'Effect': '2 inch Radius',       'To-Hit': '7',      'Dam': '2D',                 'DP': '4',  'Cost': '1500',   'Weight': '300',  'Space': '2',            'Shots': '10', 'Shot Cost': '53',    'Shot Weight': '5'     ,'Loaded Cost': '2025',   'Loaded Weight': '350',  'Mag Cost': '575',   'Mag Weight': '65'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'AutoCannon',                        'Drop-Down Name': 'AutoCannon',                                        'Ammo Type': 'Normal',                      'Abbv': 'AC',                          'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '3D',                 'DP': '4',  'Cost': '6500',   'Weight': '500',  'Space': '3',            'Shots': '10', 'Shot Cost': '75',    'Shot Weight': '10'    ,'Loaded Cost': '7250',   'Loaded Weight': '600',  'Mag Cost': '800',   'Mag Weight': '115'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'AutoCannon',                        'Drop-Down Name': 'AutoCannon - HD Ammo',                              'Ammo Type': 'HD Ammo',                     'Abbv': 'AC w/HD',                     'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '3D+3',               'DP': '4',  'Cost': '6500',   'Weight': '500',  'Space': '3',            'Shots': '10', 'Shot Cost': '150',   'Shot Weight': '20'    ,'Loaded Cost': '8000',   'Loaded Weight': '700',  'Mag Cost': '1550',  'Mag Weight': '215'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'AutoCannon',                        'Drop-Down Name': 'AutoCannon - Incendiary',                           'Ammo Type': 'Incendiary',                  'Abbv': 'Ac w/INC',                    'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '3D* (2/1)',          'DP': '4',  'Cost': '6500',   'Weight': '500',  'Space': '3',            'Shots': '10', 'Shot Cost': '113',   'Shot Weight': '10'    ,'Loaded Cost': '7625',   'Loaded Weight': '600',  'Mag Cost': '1175',  'Mag Weight': '115'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*AutoCannon',                       'Drop-Down Name': '*AutoCannon - DPU Ammo',                            'Ammo Type': 'DPU Ammo',                    'Abbv': 'AC w/DPU',                    'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '18',                 'DP': '4',  'Cost': '6500',   'Weight': '500',  'Space': '3',            'Shots': '10', 'Shot Cost': '750',   'Shot Weight': '30'    ,'Loaded Cost': '14000',  'Loaded Weight': '800',  'Mag Cost': '8300',  'Mag Weight': '315'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Gatling Cannon',                   'Drop-Down Name': '*Gatling Cannon',                                   'Ammo Type': 'Normal',                      'Abbv': 'GC',                          'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '5D',                 'DP': '5',  'Cost': '7000',   'Weight': '750',  'Space': '5',            'Shots': '10', 'Shot Cost': '45',    'Shot Weight': '15'    ,'Loaded Cost': '7450',   'Loaded Weight': '900',  'Mag Cost': '500',   'Mag Weight': '165'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Gatling Cannon',                   'Drop-Down Name': '*Gatling Cannon - HD Ammo',                         'Ammo Type': 'HD Ammo',                     'Abbv': 'GC w/HD',                     'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '5D+5',               'DP': '5',  'Cost': '7000',   'Weight': '750',  'Space': '5',            'Shots': '10', 'Shot Cost': '90',    'Shot Weight': '30'    ,'Loaded Cost': '7900',   'Loaded Weight': '1050',' Mag Cost': '950',   'Mag Weight': '315'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Gatling Cannon',                   'Drop-Down Name': '*Gatling Cannon - Incendiary',                      'Ammo Type': 'Incendiary',                  'Abbv': 'GC w/INC',                    'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '5D* (2/1)',          'DP': '5',  'Cost': '7000',   'Weight': '750',  'Space': '5',            'Shots': '10', 'Shot Cost': '68',    'Shot Weight': '15'    ,'Loaded Cost': '7675',   'Loaded Weight': '900',  'Mag Cost': '725',   'Mag Weight': '165'}
        self.weapons_small_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '',                                  'Drop-Down Name': 'LARGE BORE WEAPONS',                                'Ammo Type': '',                            'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '0',      'Weight': '0',     'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Starshell Launcher',                'Drop-Down Name': 'Starshell Launcher',                                'Ammo Type': 'Normal',                      'Abbv': 'SL',                          'Effect': '0',                   'To-Hit': '0',      'Dam': '0',                  'DP': '2',  'Cost': '500',    'Weight': '100',  'Space': '1',            'Shots': '5',  'Shot Cost': '50',    'Shot Weight': '5'     ,'Loaded Cost': '750',    'Loaded Weight': '125',  'Mag Cost': '300',   'Mag Weight': '40'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Drag Chute Harpoon',               'Drop-Down Name': '*Drag Chute Harpoon',                               'Ammo Type': 'Normal',                      'Abbv': 'DCH',                         'Effect': '0',                   'To-Hit': '9',      'Dam': '1 hit',              'DP': '2',  'Cost': '400',    'Weight': '40',   'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '400',    'Loaded Weight': '40',   'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Drag Chute Harpoon',               'Drop-Down Name': '*Drag Chute Harpoon - FP',                          'Ammo Type': 'FP',                          'Abbv': 'DCH',                         'Effect': '0',                   'To-Hit': '9',      'Dam': '1 hit',              'DP': '2',  'Cost': '550',    'Weight': '40',   'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '400',    'Loaded Weight': '40',   'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mine-Flinger',                      'Drop-Down Name': 'Mine-Flinger',                                      'Ammo Type': 'Normal',                      'Abbv': 'MF',                          'Effect': '1 inch Radius',       'To-Hit': '5 or 9', 'Dam': '2d / 1d',            'DP': '3',  'Cost': '2250',   'Weight': '275',  'Space': '3',            'Shots': '5',  'Shot Cost': '50',    'Shot Weight': '5'     ,'Loaded Cost': '2500',   'Loaded Weight': '300',  'Mag Cost': '300',   'Mag Weight': '40'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mine-Flinger',                      'Drop-Down Name': 'Mine-Flinger - Anti-Ped',                           'Ammo Type': 'Anti-Ped' ,                   'Abbv': 'MF, Anti-Ped',                'Effect': '1 inch Radius',       'To-Hit': '5 or 9', 'Dam': '2d/1d/0',            'DP': '3',  'Cost': '2250',   'Weight': '275',  'Space': '3',            'Shots': '5',  'Shot Cost': '25',    'Shot Weight': '3'     ,'Loaded Cost': '2375',   'Loaded Weight': '290',  'Mag Cost': '175',   'Mag Weight': '30'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mine-Flinger',                      'Drop-Down Name': 'Mine-Flinger - Beacon',                             'Ammo Type': 'Beacon' ,                     'Abbv': 'MF, Beacon',                  'Effect': '3 inch Radius',       'To-Hit': '5 or 9', 'Dam': '2d/1d',              'DP': '3',  'Cost': '2250',   'Weight': '275',  'Space': '3',            'Shots': '5',  'Shot Cost': '200',   'Shot Weight': '5'     ,'Loaded Cost': '3250',   'Loaded Weight': '300',  'Mag Cost': '1050',  'Mag Weight': '40'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mine-Flinger',                      'Drop-Down Name': 'Mine-Flinger - Smoke',                              'Ammo Type': 'Smoke' ,                      'Abbv': 'MF, Smoke',                   'Effect': '1 x 1',               'To-Hit': '5 or 9', 'Dam': '0',                  'DP': '3',  'Cost': '2250',   'Weight': '275',  'Space': '3',            'Shots': '5',  'Shot Cost': '45',    'Shot Weight': '5'     ,'Loaded Cost': '2475',   'Loaded Weight': '300',  'Mag Cost': '275',   'Mag Weight': '40'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mine-Flinger',                      'Drop-Down Name': 'Mine-Flinger - Hot Smoke',                          'Ammo Type': 'Hot Smoke' ,                  'Abbv': 'MF, Hot Smoke',               'Effect': '1 x 1',               'To-Hit': '5 or 9', 'Dam': '0',                  'DP': '3',  'Cost': '2250',   'Weight': '275',  'Space': '3',            'Shots': '5',  'Shot Cost': '55',    'Shot Weight': '5'     ,'Loaded Cost': '2525',   'Loaded Weight': '300',  'Mag Cost': '325',   'Mag Weight': '40'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mine-Flinger',                      'Drop-Down Name': 'Mine-Flinger - Paint',                              'Ammo Type': 'Paint' ,                      'Abbv': 'MF, Paint',                   'Effect': '1 x 1',               'To-Hit': '5 or 9', 'Dam': '0',                  'DP': '3',  'Cost': '2250',   'Weight': '275',  'Space': '3',            'Shots': '5',  'Shot Cost': '45',    'Shot Weight': '5'     ,'Loaded Cost': '2475',   'Loaded Weight': '300',  'Mag Cost': '275',   'Mag Weight': '40'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mine-Flinger',                      'Drop-Down Name': 'Mine-Flinger - Paint, Glow-in-the-dark',            'Ammo Type': 'Paint, Glow-in-the-dark',     'Abbv': 'MF, GLOW',                    'Effect': '1 x 1',               'To-Hit': '5 or 9', 'Dam': '0',                  'DP': '3',  'Cost': '2250',   'Weight': '275',  'Space': '3',            'Shots': '5',  'Shot Cost': '105',   'Shot Weight': '5'     ,'Loaded Cost': '2775',   'Loaded Weight': '300',  'Mag Cost': '575',   'Mag Weight': '40'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mine-Flinger',                      'Drop-Down Name': 'Mine-Flinger - Flame Cloud',                        'Ammo Type': 'Flame Cloud' ,                'Abbv': 'MF, Flame Cloud',             'Effect': '1 x 1',               'To-Hit': '5 or 9', 'Dam': '1d-1 (3/1)',         'DP': '3',  'Cost': '2250',   'Weight': '275',  'Space': '3',            'Shots': '5',  'Shot Cost': '145',   'Shot Weight': '5'     ,'Loaded Cost': '2975',   'Loaded Weight': '300',  'Mag Cost': '775',   'Mag Weight': '40'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mine-Flinger',                      'Drop-Down Name': 'Mine-Flinger - Tear Gas',                           'Ammo Type': 'Tear Gas' ,                   'Abbv': 'MF, Tear Gas',                'Effect': '1 x 1',               'To-Hit': '5 or 9', 'Dam': '0',                  'DP': '3',  'Cost': '2250',   'Weight': '275',  'Space': '3',            'Shots': '5',  'Shot Cost': '65',    'Shot Weight': '5'     ,'Loaded Cost': '2575',   'Loaded Weight': '300',  'Mag Cost': '375',   'Mag Weight': '40'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mine-Flinger',                      'Drop-Down Name': 'Mine-Flinger - Toxin Gas',                          'Ammo Type': 'Toxin Gas',                   'Abbv': 'MF, Toxin Gas',               'Effect': '1 x 1',               'To-Hit': '5 or 9', 'Dam': '0',                  'DP': '3',  'Cost': '2250',   'Weight': '275',  'Space': '3',            'Shots': '5',  'Shot Cost': '4025',  'Shot Weight': '5'     ,'Loaded Cost': '22375',  'Loaded Weight': '300',  'Mag Cost': '20175', 'Mag Weight': '40'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mine-Flinger',                      'Drop-Down Name': 'Mine-Flinger - Fake Mines',                         'Ammo Type': 'Fake Mines',                  'Abbv': 'MF, Fake Mines',              'Effect': '0',                   'To-Hit': '5 or 9', 'Dam': '0',                  'DP': '3',  'Cost': '2250',   'Weight': '275',  'Space': '3',            'Shots': '5',  'Shot Cost': '10',    'Shot Weight': '5'     ,'Loaded Cost': '2300',   'Loaded Weight': '300',  'Mag Cost': '100',   'Mag Weight': '40'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mine-Flinger',                      'Drop-Down Name': 'Mine-Flinger - Floating Mines',                     'Ammo Type': 'Floating Mines',              'Abbv': 'MF, Floating',                'Effect': '1 inch Radius',       'To-Hit': '5 or 9', 'Dam': '2d/1d',              'DP': '3',  'Cost': '2250',   'Weight': '275',  'Space': '3',            'Shots': '5',  'Shot Cost': '100',   'Shot Weight': '5'     ,'Loaded Cost': '2750',   'Loaded Weight': '300',  'Mag Cost': '550',   'Mag Weight': '40'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mine-Flinger',                      'Drop-Down Name': 'Mine-Flinger - Napalm',                             'Ammo Type': 'Napalm',                      'Abbv': 'MF, Napalm',                  'Effect': '1 inch Radius',       'To-Hit': '5 or 9', 'Dam': '1d (4/3)',           'DP': '3',  'Cost': '2250',   'Weight': '275',  'Space': '3',            'Shots': '5',  'Shot Cost': '60',    'Shot Weight': '5'     ,'Loaded Cost': '2550',   'Loaded Weight': '300',  'Mag Cost': '350',   'Mag Weight': '40'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mine-Flinger',                      'Drop-Down Name': 'Mine-Flinger - StickyFoam Neutralizer',             'Ammo Type': 'StickyFoam Neutralizer',      'Abbv': 'MF, SF Neut',                 'Effect': '1 inch Radius',       'To-Hit': '5 or 9', 'Dam': '*',                  'DP': '3',  'Cost': '2250',   'Weight': '275',  'Space': '3',            'Shots': '5',  'Shot Cost': '250',   'Shot Weight': '5'     ,'Loaded Cost': '3500',   'Loaded Weight': '300',  'Mag Cost': '1300',  'Mag Weight': '40'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Oil/Paint Gun',                     'Drop-Down Name': 'Oil/Paint Gun',                                     'Ammo Type': 'Normal',                      'Abbv': 'OPG',                         'Effect': '1/2 inchx1/2 inch',   'To-Hit': '9',      'Dam': '0',                  'DP': '3',  'Cost': '1000',   'Weight': '250',  'Space': '3',            'Shots': '10', 'Shot Cost': '25',    'Shot Weight': '5'     ,'Loaded Cost': '1250',   'Loaded Weight': '300',  'Mag Cost': '300',   'Mag Weight': '65'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Oil/Paint Gun',                     'Drop-Down Name': 'Oil/Paint Gun - Flaming Oil',                       'Ammo Type': 'Flaming Oil',                 'Abbv': 'OPG/FLAME',                   'Effect': '1/2 inchx1/2 inch',   'To-Hit': '9',      'Dam': '1D-2 (3/2)',         'DP': '3',  'Cost': '1000',   'Weight': '250',  'Space': '3',            'Shots': '10', 'Shot Cost': '90',    'Shot Weight': '5'     ,'Loaded Cost': '1900',   'Loaded Weight': '300',  'Mag Cost': '950',   'Mag Weight': '65'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Oil/Paint Gun',                     'Drop-Down Name': 'Oil/Paint Gun - HT Flaming Oil',                    'Ammo Type': 'HT Flaming Oil',              'Abbv': 'OPG/HT FLAME',                'Effect': '1/2 inchx1/2 inch',   'To-Hit': '9',      'Dam': '1D (4/1)',           'DP': '3',  'Cost': '1000',   'Weight': '250',  'Space': '3',            'Shots': '10', 'Shot Cost': '360',   'Shot Weight': '7.5'   ,'Loaded Cost': '4600',   'Loaded Weight': '325',  'Mag Cost': '3650',  'Mag Weight': '90'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Oil/Paint Gun',                     'Drop-Down Name': 'Oil/Paint Gun - Glow-in-the-dark Paint',            'Ammo Type': 'Glow-in-the-dark Paint',      'Abbv': 'OPG/GLOW',                    'Effect': '1/2 inchx1/2 inch',   'To-Hit': '9',      'Dam': '0',                  'DP': '3',  'Cost': '1000',   'Weight': '250',  'Space': '3',            'Shots': '10', 'Shot Cost': '100',   'Shot Weight': '5'     ,'Loaded Cost': '2000',   'Loaded Weight': '300',  'Mag Cost': '1050',  'Mag Weight': '65'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Oil/Paint Gun',                     'Drop-Down Name': 'Oil/Paint Gun - Ice Ammo',                          'Ammo Type': 'Ice Ammo',                    'Abbv': 'OPG/Ice',                     'Effect': '1/2 inchx1/2 inch',   'To-Hit': '9',      'Dam': '0',                  'DP': '3',  'Cost': '1000',   'Weight': '250',  'Space': '3',            'Shots': '10', 'Shot Cost': '40',    'Shot Weight': '5'     ,'Loaded Cost': '1400',   'Loaded Weight': '300',  'Mag Cost': '450',   'Mag Weight': '65'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Oil/Paint Gun',                     'Drop-Down Name': 'Oil/Paint Gun - Sand Ammo',                         'Ammo Type': 'Sand Ammo',                   'Abbv': 'OPG/Sand',                    'Effect': '1/2 inchx1/2 inch',   'To-Hit': '9',      'Dam': '0',                  'DP': '3',  'Cost': '1000',   'Weight': '250',  'Space': '3',            'Shots': '10', 'Shot Cost': '10',    'Shot Weight': '5'     ,'Loaded Cost': '1100',   'Loaded Weight': '300',  'Mag Cost': '150',   'Mag Weight': '65'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Oil/Paint Gun',                     'Drop-Down Name': 'Oil/Paint Gun - Paint',                             'Ammo Type': 'Paint',                       'Abbv': 'OPG',                         'Effect': '1/2 inchx1/2 inch',   'To-Hit': '9',      'Dam': '0',                  'DP': '3',  'Cost': '1000',   'Weight': '250',  'Space': '3',            'Shots': '10', 'Shot Cost': '25',    'Shot Weight': '5'     ,'Loaded Cost': '1250',   'Loaded Weight': '300',  'Mag Cost': '300',   'Mag Weight': '65'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Oil/Paint Gun',                     'Drop-Down Name': 'Oil/Paint Gun - StickyFoam Neutralizer',            'Ammo Type': 'StickyFoam Neutralizer',      'Abbv': 'OPG/SF Neut',                 'Effect': '1/x1/2 inch',         'To-Hit': '9',      'Dam': '0',                  'DP': '3',  'Cost': '1000',   'Weight': '250',  'Space': '3',            'Shots': '10', 'Shot Cost': '125',   'Shot Weight': '5'     ,'Loaded Cost': '2250',   'Loaded Weight': '300',  'Mag Cost': '1300',  'Mag Weight': '65'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Spike Gun',                         'Drop-Down Name': 'Spike Gun',                                         'Ammo Type': 'Normal',                      'Abbv': 'SG',                          'Effect': '1/2 inchx1/2 inch',   'To-Hit': '7',      'Dam': '1D',                 'DP': '2',  'Cost': '750',    'Weight': '150',  'Space': '2',            'Shots': '10', 'Shot Cost': '40',    'Shot Weight': '10'    ,'Loaded Cost': '1150',   'Loaded Weight': '250',  'Mag Cost': '450',   'Mag Weight': '115'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Rapid Fire Tank Gun',              'Drop-Down Name': '*Rapid Fire Tank Gun',                              'Ammo Type': 'Normal',                      'Abbv': 'RFTG',                        'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '6D',                 'DP': '8',  'Cost': '9500',   'Weight': '900',  'Space': '6',            'Shots': '10', 'Shot Cost': '25',    'Shot Weight': '10'    ,'Loaded Cost': '9750',   'Loaded Weight': '1000', 'Mag Cost': '300',   'Mag Weight': '115'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Rapid Fire Tank Gun',              'Drop-Down Name': '*Rapid Fire Tank Gun - HEAT Ammo',                  'Ammo Type': 'HEAT Ammo',                   'Abbv': 'RFTG w/HEAT',                 'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '6D+6',               'DP': '8',  'Cost': '9500',   'Weight': '900',  'Space': '6',            'Shots': '10', 'Shot Cost': '38',    'Shot Weight': '10'    ,'Loaded Cost': '9875',   'Loaded Weight': '1000', 'Mag Cost': '440',   'Mag Weight': '115'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Rapid Fire Tank Gun',              'Drop-Down Name': '*Rapid Fire Tank Gun - HESH',                       'Ammo Type': 'HESH',                        'Abbv': 'RFTGw/HESH',                  'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '6D*',                'DP': '8',  'Cost': '9500',   'Weight': '900',  'Space': '6',            'Shots': '10', 'Shot Cost': '38',    'Shot Weight': '10'    ,'Loaded Cost': '9875',   'Loaded Weight': '1000', 'Mag Cost': '440',   'Mag Weight': '115'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Rapid Fire Tank Gun',              'Drop-Down Name': '*Rapid Fire Tank Gun - APFSDS',                     'Ammo Type': 'APFSDS',                      'Abbv': 'RFTG w/APFSDS',               'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '6D+12',              'DP': '8',  'Cost': '9500',   'Weight': '900',  'Space': '6',            'Shots': '10', 'Shot Cost': '50',    'Shot Weight': '15'    ,'Loaded Cost': '10000',  'Loaded Weight': '1050', 'Mag Cost': '550',   'Mag Weight': '165'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Rapid Fire Tank Gun',              'Drop-Down Name': '*Rapid Fire Tank Gun - DPU Ammo',                   'Ammo Type': 'DPU Ammo',                    'Abbv': 'RFTG w/DPU',                  'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '36',                 'DP': '8',  'Cost': '9500',   'Weight': '900',  'Space': '6',            'Shots': '10', 'Shot Cost': '250',   'Shot Weight': '30'    ,'Loaded Cost': '12000',  'Loaded Weight': '1200', 'Mag Cost': '2550',  'Mag Weight': '315'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Blast Cannon',                      'Drop-Down Name': 'Blast Cannon',                                      'Ammo Type': 'Normal',                      'Abbv': 'BC',                          'Effect': '2 inch Radius',       'To-Hit': '7',      'Dam': '4D',                 'DP': '5',  'Cost': '4500',   'Weight': '500',  'Space': '4',            'Shots': '10', 'Shot Cost': '100',   'Shot Weight': '10'    ,'Loaded Cost': '5500',   'Loaded Weight': '600',  'Mag Cost': '1050',  'Mag Weight': '115'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Blast Cannon',                     'Drop-Down Name': '*Blast Cannon - HEAT',                              'Ammo Type': 'HEAT',                        'Abbv': 'BC w/HEAT',                   'Effect': '2 inch Radius',       'To-Hit': '7',      'Dam': '4D+4',               'DP': '5',  'Cost': '4500',   'Weight': '500',  'Space': '4',            'Shots': '10', 'Shot Cost': '150',   'Shot Weight': '10'    ,'Loaded Cost': '6000',   'Loaded Weight': '600',  'Mag Cost': '1550',  'Mag Weight': '115'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Blast Cannon',                      'Drop-Down Name': 'Blast Cannon - HESH',                               'Ammo Type': 'HESH',                        'Abbv': 'BC w/HESH',                   'Effect': '2 inch Radius',       'To-Hit': '7',      'Dam': '4D*',                'DP': '5',  'Cost': '4500',   'Weight': '500',  'Space': '4',            'Shots': '10', 'Shot Cost': '150',   'Shot Weight': '10'    ,'Loaded Cost': '6000',   'Loaded Weight': '600',  'Mag Cost': '1050',  'Mag Weight': '115'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Heavy Recoiless Rifle',            'Drop-Down Name': '*Heavy Recoiless Rifle',                            'Ammo Type': 'Normal',                      'Abbv': 'HRR',                         'Effect': '2 inch Radius',       'To-Hit': '7',      'Dam': '7D',                 'DP': '9',  'Cost': '9000',   'Weight': '1000', 'Space': '8',            'Shots': '10', 'Shot Cost': '150',   'Shot Weight': '15'    ,'Loaded Cost': '10500',  'Loaded Weight': '1150', 'Mag Cost': '1550',  'Mag Weight': '165'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Heavy Recoiless Rifle',            'Drop-Down Name': '*Heavy Recoiless Rifle - HEAT',                     'Ammo Type': 'HEAT',                        'Abbv': 'HRR w/HEAT',                  'Effect': '2 inch Radius',       'To-Hit': '7',      'Dam': '7D+7',               'DP': '9',  'Cost': '9000',   'Weight': '1000', 'Space': '8',            'Shots': '10', 'Shot Cost': '225',   'Shot Weight': '15'    ,'Loaded Cost': '11250',  'Loaded Weight': '1150', 'Mag Cost': '2300',  'Mag Weight': '165'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Heavy Recoiless Rifle',            'Drop-Down Name': '*Heavy Recoiless Rifle - HESH',                     'Ammo Type': 'HESH',                        'Abbv': 'HRR w/HESH',                  'Effect': '2 inch Radius',       'To-Hit': '7',      'Dam': '7D*',                'DP': '9',  'Cost': '9000',   'Weight': '1000', 'Space': '8',            'Shots': '10', 'Shot Cost': '225',   'Shot Weight': '15'    ,'Loaded Cost': '11250',  'Loaded Weight': '1150', 'Mag Cost': '2300',  'Mag Weight': '165'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Magnetic Cannon',                  'Drop-Down Name': '*Magnetic Cannon',                                  'Ammo Type': 'Normal',                      'Abbv': 'MC',                          'Effect': '0',                   'To-Hit': '7',      'Dam': '13D+26',             'DP': '10', 'Cost': '250000', 'Weight': '4000', 'Space': '12',           'Shots': '10', 'Shot Cost': '100',   'Shot Weight': '10'    ,'Loaded Cost': '251000', 'Loaded Weight': '4100', 'Mag Cost': '1050',  'Mag Weight': '115'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Anti-Tank Gun',                     'Drop-Down Name': 'Anti-Tank Gun',                                     'Ammo Type': 'Normal',                      'Abbv': 'ATG',                         'Effect': '2 inch Radius',       'To-Hit': '8',      'Dam': '3D',                 'DP': '5',  'Cost': '2000',   'Weight': '600',  'Space': '3',            'Shots': '10', 'Shot Cost': '50',    'Shot Weight': '10'    ,'Loaded Cost': '2500',   'Loaded Weight': '700',  'Mag Cost': '550',   'Mag Weight': '115'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Anti-Tank Gun',                     'Drop-Down Name': 'Anti-Tank Gun - HEAT',                              'Ammo Type': 'HEAT',                        'Abbv': 'ATG w/HEAT',                  'Effect': '0',                   'To-Hit': '8',      'Dam': '3D+3',               'DP': '5',  'Cost': '2000',   'Weight': '600',  'Space': '3',            'Shots': '10', 'Shot Cost': '75',    'Shot Weight': '10'    ,'Loaded Cost': '2750',   'Loaded Weight': '700',  'Mag Cost': '800',   'Mag Weight': '115'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Anti-Tank Gun',                     'Drop-Down Name': 'Anti-Tank Gun - HESH',                              'Ammo Type': 'HESH',                        'Abbv': 'ATG w/HESH',                  'Effect': '0',                   'To-Hit': '8',      'Dam': '3D',                 'DP': '5',  'Cost': '2000',   'Weight': '600',  'Space': '3',            'Shots': '10', 'Shot Cost': '75',    'Shot Weight': '10'    ,'Loaded Cost': '2750',   'Loaded Weight': '700',  'Mag Cost': '800',   'Mag Weight': '115'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Anti-Tank Gun',                     'Drop-Down Name': 'Anti-Tank Gun - APFSDS',                            'Ammo Type': 'APFSDS',                      'Abbv': 'ATG w/APFSDS',                'Effect': '0',                   'To-Hit': '8',      'Dam': '3D+6',               'DP': '5',  'Cost': '2000',   'Weight': '600',  'Space': '3',            'Shots': '10', 'Shot Cost': '100',   'Shot Weight': '15'    ,'Loaded Cost': '3000',   'Loaded Weight': '750',  'Mag Cost': '1050',  'Mag Weight': '165'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Anti-Tank Gun',                     'Drop-Down Name': 'Anti-Tank Gun - DPU Ammo',                          'Ammo Type': 'DPU Ammo',                    'Abbv': 'ATG w/DPU',                   'Effect': '0',                   'To-Hit': '8',      'Dam': '18',                 'DP': '5',  'Cost': '2000',   'Weight': '600',  'Space': '3',            'Shots': '10', 'Shot Cost': '500',   'Shot Weight': '30'    ,'Loaded Cost': '7000',   'Loaded Weight': '800',  'Mag Cost': '5050',  'Mag Weight': '215'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Tank Gun 75mm',                    'Drop-Down Name': '*Tank Gun 75mm',                                    'Ammo Type': 'Normal',                      'Abbv': 'TG',                          'Effect': '2 inch Radius',       'To-Hit': '7',      'Dam': '8D',                 'DP': '10', 'Cost': '10000',  'Weight': '1200', 'Space': '10',           'Shots': '10', 'Shot Cost': '100',   'Shot Weight': '20'    ,'Loaded Cost': '11000',  'Loaded Weight': '1400', 'Mag Cost': '1050',  'Mag Weight': '215'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Tank Gun 75mm',                    'Drop-Down Name': '*Tank Gun 75mm - HEAT',                             'Ammo Type': 'HEAT',                        'Abbv': 'TG w/HEAT',                   'Effect': '0',                   'To-Hit': '7',      'Dam': '8D+8',               'DP': '10', 'Cost': '10000',  'Weight': '1200', 'Space': '10',           'Shots': '10', 'Shot Cost': '150',   'Shot Weight': '20'    ,'Loaded Cost': '11500',  'Loaded Weight': '1400', 'Mag Cost': '1550',  'Mag Weight': '215'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Tank Gun 75mm',                    'Drop-Down Name': '*Tank Gun 75mm - HESH',                             'Ammo Type': 'HESH',                        'Abbv': 'TG w/HESH',                   'Effect': '0',                   'To-Hit': '7',      'Dam': '8D',                 'DP': '10', 'Cost': '10000',  'Weight': '1200', 'Space': '10',           'Shots': '10', 'Shot Cost': '150',   'Shot Weight': '20'    ,'Loaded Cost': '11500',  'Loaded Weight': '1400', 'Mag Cost': '1550',  'Mag Weight': '215'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Tank Gun 75mm',                    'Drop-Down Name': '*Tank Gun 75mm - APFSDS',                           'Ammo Type': 'APFSDS',                      'Abbv': 'TG w/APFSDS',                 'Effect': '0',                   'To-Hit': '7',      'Dam': '8D+16',              'DP': '10', 'Cost': '10000',  'Weight': '1200', 'Space': '10',           'Shots': '10', 'Shot Cost': '200',   'Shot Weight': '30'    ,'Loaded Cost': '12000',  'Loaded Weight': '1500', 'Mag Cost': '2050',  'Mag Weight': '315'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Tank Gun 75mm',                    'Drop-Down Name': '*Tank Gun 75mm - Beehive',                          'Ammo Type': 'Beehive',                     'Abbv': 'TG w/BEE',                    'Effect': '2" Path',             'To-Hit': '2',      'Dam': '4D',                 'DP': '10', 'Cost': '10000',  'Weight': '1200', 'Space': '10',           'Shots': '10', 'Shot Cost': '300',   'Shot Weight': '20'    ,'Loaded Cost': '12000',  'Loaded Weight': '1400', 'Mag Cost': '2050',  'Mag Weight': '215'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Tank Gun 75mm',                    'Drop-Down Name': '*Tank Gun 75mm - DPU Ammo',                         'Ammo Type': 'DPU Ammo',                    'Abbv': 'TG w/DPU',                    'Effect': '0',                   'To-Hit': '7',      'Dam': '48',                 'DP': '10', 'Cost': '10000',  'Weight': '1200', 'Space': '10',           'Shots': '10', 'Shot Cost': '1000',  'Shot Weight': '60'    ,'Loaded Cost': '20000',  'Loaded Weight': '1800', 'Mag Cost': '10050', 'Mag Weight': '615'}
        self.weapons_large_bore_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '',                                  'Drop-Down Name': 'GRENADE LAUNCHERS AND MAGAZINES',                   'Ammo Type': '',                            'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '0',      'Weight': '0',     'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_launchers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '',                                  'Drop-Down Name': '----Buy grenades seperately, below----',            'Ammo Type': '',                            'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '0',      'Weight': '0',     'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_launchers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade Launcher',                  'Drop-Down Name': 'Grenade Launcher - Empty',                          'Ammo Type': 'Empty',                       'Abbv': 'GL',                          'Effect': 'Grenade',             'To-Hit': '7',      'Dam': 'Grenade',            'DP': '2',  'Cost': '1000',   'Weight': '200',  'Space': '2',            'Shots': '10', 'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '1000',   'Loaded Weight': '200',  'Mag Cost': '50',    'Mag Weight': '15'}
        self.weapons_grenade_launchers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Auto Grenade Launcher',            'Drop-Down Name': '*Auto Grenade Launcher - Empty',                    'Ammo Type': 'Empty',                       'Abbv': 'AGL',                         'Effect': 'Grenade',             'To-Hit': '7',      'Dam': 'Grenade',            'DP': '3',  'Cost': '5000',   'Weight': '250',  'Space': '2',            'Shots': '20', 'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '5000',   'Loaded Weight': '250',  'Mag Cost': '50',    'Mag Weight': '15'}
        self.weapons_grenade_launchers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '',                                  'Drop-Down Name': 'GRENADE AMMO - buy impact fuses seperately',        'Ammo Type': '',                            'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '0',      'Weight': '0',     'Space': '0',             'Shots': '0',  'Shot Cost': '0',     'Shot Weight': ''      ,'Loaded Cost': '1000',   'Loaded Weight': '50',   'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_launchers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '',                                  'Drop-Down Name': '--Mix freely, buy extra mags with launchers--',     'Ammo Type': '',                            'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '0',      'Weight': '0',     'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Fuse',                              'Drop-Down Name': 'Impact Fuses, per grenade',                         'Ammo Type': 'Impact Fuse',                 'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '50',     'Weight': '0',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - Chem-Laser',                              'Ammo Type': 'Chem-Laser',                  'Abbv': '',                            'Effect': '0',                   'To-Hit': '7',      'Dam': '1D+1',               'DP': '',   'Cost': '200',    'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - Concussion',                              'Ammo Type': 'Concussion',                  'Abbv': '',                            'Effect': '1 R / 2 R',           'To-Hit': '',       'Dam': '1 point',            'DP': '',   'Cost': '40',     'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - Explosive',                               'Ammo Type': 'Explosive',                   'Abbv': '',                            'Effect': '1/2 inch R / 2R',     'To-Hit': '',       'Dam': '1D',                 'DP': '',   'Cost': '25',     'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - Fake',                                    'Ammo Type': 'Fake',                        'Abbv': '',                            'Effect': 'fake',                'To-Hit': '',       'Dam': '0',                  'DP': '',   'Cost': '5',      'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - Flaming Oil',                             'Ammo Type': 'Flaming Oil',                 'Abbv': '',                            'Effect': '1/2 inch x 1/2 inch', 'To-Hit': '',       'Dam': '1d-2 (3/2)',         'DP': '',   'Cost': '75',     'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - Flash',                                   'Ammo Type': 'Flash',                       'Abbv': '',                            'Effect': '2 inch Radius',       'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '150',    'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - Flechette',                               'Ammo Type': 'Flechette',                   'Abbv': '',                            'Effect': '2 Burst',             'To-Hit': '',       'Dam': '1d (peds)',          'DP': '',   'Cost': '20',     'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - Foam',                                    'Ammo Type': 'Foam',                        'Abbv': '',                            'Effect': '1/2 inch Radius',     'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '30',     'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - HESH',                                    'Ammo Type': 'HESH',                        'Abbv': '',                            'Effect': '0',                   'To-Hit': '',       'Dam': '2D',                 'DP': '',   'Cost': '90',     'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - Net',                                     'Ammo Type': 'Net',                         'Abbv': '',                            'Effect': '1/2 inchx1/2 inch',   'To-Hit': '',       'Dam': '0',                  'DP': '',   'Cost': '100',    'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - Net, Det-Cord',                           'Ammo Type': 'Net, Det-Cord',               'Abbv': '',                            'Effect': '1/2 inchx1/2 inch',   'To-Hit': '',       'Dam': '1d-5',               'DP': '',   'Cost': '200',    'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - Paint',                                   'Ammo Type': 'Paint',                       'Abbv': '',                            'Effect': '1 x 1',               'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '20',     'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - Smoke',                                   'Ammo Type': 'Smoke',                       'Abbv': '',                            'Effect': '1 x 1',               'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '20',     'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - StickyFoam Neutralizer',                  'Ammo Type': 'StickyFoam Neutralizer',      'Abbv': '',                            'Effect': '1 x 1',               'To-Hit': '',       'Dam': '*',                  'DP': '',   'Cost': '125',    'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - Tear Gas',                                'Ammo Type': 'Tear Gas',                    'Abbv': '',                            'Effect': '1 x 1',               'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '30',     'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - Thermite',                                'Ammo Type': 'Thermite',                    'Abbv': '',                            'Effect': '1/2 inch Radius',     'To-Hit': '',       'Dam': '1D',                 'DP': '',   'Cost': '100',    'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Grenade',                           'Drop-Down Name': 'Grenade - White Phosphorus',                        'Ammo Type': 'White Phosphorus',            'Abbv': '',                            'Effect': '1/2 inch Radius',     'To-Hit': '',       'Dam': '1D',                 'DP': '',   'Cost': '75',     'Weight': '4',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Concussion, AGL',                        'Ammo Type': 'Concussion, AGL',             'Abbv': '',                            'Effect': '1 inch R / 2 inch R', 'To-Hit': '',       'Dam': '1 point',            'DP': '',   'Cost': '60',     'Weight': '5',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Explosive, AGL',                         'Ammo Type': 'Explosive, AGL',              'Abbv': '',                            'Effect': '1/2 inch R / 2R',     'To-Hit': '',       'Dam': '1D',                 'DP': '',   'Cost': '45',     'Weight': '5',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Fake, AGL',                              'Ammo Type': 'Fake, AGL',                   'Abbv': '',                            'Effect': 'fake',                'To-Hit': '',       'Dam': '0',                  'DP': '',   'Cost': '25',     'Weight': '5',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Flaming Oil, AGL',                       'Ammo Type': 'Flaming Oil, AGL',            'Abbv': '',                            'Effect': '1/2 inch x 1/2 inch', 'To-Hit': '',       'Dam': '1d-2 (3/2)',         'DP': '',   'Cost': '95',     'Weight': '5',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Flash, AGL',                             'Ammo Type': 'Flash, AGL',                  'Abbv': '',                            'Effect': '2 inch Radius',       'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '170',    'Weight': '5',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Flechette, AGL',                         'Ammo Type': 'Flechette, AGL',              'Abbv': '',                            'Effect': '2 inch Burst',        'To-Hit': '',       'Dam': '1d (peds)',          'DP': '',   'Cost': '40',     'Weight': '5',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Foam, AGL',                              'Ammo Type': 'Foam, AGL',                   'Abbv': '',                            'Effect': '1/2 inch Radius',     'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '50',     'Weight': '5',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - HESH, AGL',                              'Ammo Type': 'HESH, AGL',                   'Abbv': '',                            'Effect': '0',                   'To-Hit': '',       'Dam': '2D',                 'DP': '',   'Cost': '110',    'Weight': '5',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Paint, AGL',                             'Ammo Type': 'Paint, AGL',                  'Abbv': '',                            'Effect': '1 x 1',               'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '40',     'Weight': '5',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Smoke, AGL',                             'Ammo Type': 'Smoke, AGL',                  'Abbv': '',                            'Effect': '1 x 1',               'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '40',     'Weight': '5',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - StickyFoam Neutralizer, AGL',            'Ammo Type': 'StickyFoam Neutralizer, AGL', 'Abbv': '',                            'Effect': '1 x 1',               'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '225',    'Weight': '5',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Tear Gas, AGL',                          'Ammo Type': 'Tear Gas, AGL',               'Abbv': '',                            'Effect': '1 x 1',               'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '50',     'Weight': '5',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Thermite, AGL',                          'Ammo Type': 'Thermite, AGL',               'Abbv': '',                            'Effect': '1/2 inch Radius',     'To-Hit': '',       'Dam': '1D',                 'DP': '',   'Cost': '120',    'Weight': '5',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - White Phosphorus, AGL',                  'Ammo Type': 'White Phosphorus, AGL',       'Abbv': '',                            'Effect': '1/2 inch Radius',     'To-Hit': '',       'Dam': '1D',                 'DP': '',   'Cost': '95',     'Weight': '5',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Concussion, HV AGL',                     'Ammo Type': 'Concussion, HV AGL',          'Abbv': '',                            'Effect': '1 R / 2 R',           'To-Hit': '',       'Dam': '1 point',            'DP': '',   'Cost': '90',     'Weight': '8',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Explosive, HV AGL',                      'Ammo Type': 'Explosive, HV AGL',           'Abbv': '',                            'Effect': '1/2 inch R / 2R',     'To-Hit': '',       'Dam': '1D',                 'DP': '',   'Cost': '75',     'Weight': '8',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Fake, HV AGL',                           'Ammo Type': 'Fake, HV AGL',                'Abbv': '',                            'Effect': 'fake',                'To-Hit': '',       'Dam': '0',                  'DP': '',   'Cost': '55',     'Weight': '8',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Flaming Oil, HV AGL',                    'Ammo Type': 'Flaming Oil, HV AGL',         'Abbv': '',                            'Effect': '1/2 inch x 1/2 inch', 'To-Hit': '',       'Dam': '1d-2 (3/2)',         'DP': '',   'Cost': '125',    'Weight': '8',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Flash, HV AGL',                          'Ammo Type': 'Flash, HV AGL',               'Abbv': '',                            'Effect': '2 inch Radius',       'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '200',    'Weight': '8',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Flechette, HV AGL',                      'Ammo Type': 'Flechette, HV AGL',           'Abbv': '',                            'Effect': '2 inch Burst',        'To-Hit': '',       'Dam': '1d (peds)',          'DP': '',   'Cost': '70',     'Weight': '8',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Foam, HV AGL',                           'Ammo Type': 'Foam, HV AGL',                'Abbv': '',                            'Effect': '1/2 inch Radius',     'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '80',     'Weight': '8',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Paint, HV AGL',                          'Ammo Type': 'Paint, HV AGL',               'Abbv': '',                            'Effect': '1 x 1',               'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '70',     'Weight': '8',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Smoke, HV AGL',                          'Ammo Type': 'Smoke, HV AGL',               'Abbv': '',                            'Effect': '1 x 1',               'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '70',     'Weight': '8',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Tear Gas, HV AGL',                       'Ammo Type': 'Tear Gas, HV AGL',            'Abbv': '',                            'Effect': '1 x 1',               'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '80',     'Weight': '8',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - Thermite, HV AGL',                       'Ammo Type': 'Thermite, HV AGL',            'Abbv': '',                            'Effect': '1/2 inch Radius',     'To-Hit': '',       'Dam': '1D',                 'DP': '',   'Cost': '150',    'Weight': '8',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Grenade',                          'Drop-Down Name': '*Grenade - White Phosphorus, HV AGL',               'Ammo Type': 'White Phosphorus, HV AGL',    'Abbv': '',                            'Effect': '1/2 inch Radius',     'To-Hit': '',       'Dam': '1D',                 'DP': '',   'Cost': '125',    'Weight': '8',    'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_grenade_ammo_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '',                                  'Drop-Down Name': 'ROCKETS',                                           'Ammo Type': '',                            'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '0',      'Weight': '0',     'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mini Rocket',                       'Drop-Down Name': 'Mini Rocket',                                       'Ammo Type': 'Normal',                      'Abbv': 'MNR',                         'Effect': '1/2 inch Radius',     'To-Hit': '9',      'Dam': '1D-1',               'DP': '1',  'Cost': '50',     'Weight': '20',   'Space': '0.3333333333', 'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '50',     'Loaded Weight': '20',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mini Rocket',                       'Drop-Down Name': 'Mini Rocket - Armor Piercing',                      'Ammo Type': 'Armor Piercing',              'Abbv': 'MNR- AP',                     'Effect': '',                    'To-Hit': '9',      'Dam': '1D',                 'DP': '1',  'Cost': '75',     'Weight': '20',   'Space': '0.3333333333', 'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '75',     'Loaded Weight': '20',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mini Rocket',                       'Drop-Down Name': 'Mini Rocket - Incendiary',                          'Ammo Type': 'Incendiary',                  'Abbv': 'MNR-Incendiary',              'Effect': '1/2 inch Radius',     'To-Hit': '9',      'Dam': '1D* (1/0)',          'DP': '1',  'Cost': '100',    'Weight': '30',   'Space': '0.3333333333', 'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '100',    'Loaded Weight': '30',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mini Rocket',                       'Drop-Down Name': 'Mini Rocket - Chaff',                               'Ammo Type': 'Chaff',                       'Abbv': 'MNR-Chaff',                   'Effect': '1/2 inch x 1',        'To-Hit': '9',      'Dam': '',                   'DP': '1',  'Cost': '45',     'Weight': '20',   'Space': '0.3333333333', 'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '45',     'Loaded Weight': '20',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mini Rocket',                       'Drop-Down Name': 'Mini Rocket - Foam',                                'Ammo Type': 'Foam',                        'Abbv': 'MNR-Foam',                    'Effect': '1/2 inch x 1/2 inch', 'To-Hit': '9',      'Dam': '',                   'DP': '1',  'Cost': '25',     'Weight': '20',   'Space': '0.3333333333', 'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '25',     'Loaded Weight': '20',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mini Rocket',                       'Drop-Down Name': 'Mini Rocket - Smoke',                               'Ammo Type': 'Smoke',                       'Abbv': 'MNR-Smoke',                   'Effect': '1/2 inch x 2',        'To-Hit': '9',      'Dam': '',                   'DP': '1',  'Cost': '50',     'Weight': '20',   'Space': '0.3333333333', 'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '50',     'Loaded Weight': '20',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mini Rocket',                       'Drop-Down Name': 'Mini Rocket - Hot Smoke',                           'Ammo Type': 'Hot Smoke',                   'Abbv': 'MNR-Hot Smoke',               'Effect': '1/2 inch x 2',        'To-Hit': '9',      'Dam': '',                   'DP': '1',  'Cost': '50',     'Weight': '20',   'Space': '0.3333333333', 'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '50',     'Loaded Weight': '20',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Mini Rocket',                       'Drop-Down Name': 'Mini Rocket - Tear Gas',                            'Ammo Type': 'Tear Gas',                    'Abbv': 'MNR-Tear Gas',                'Effect': '1/2 inch x 2',        'To-Hit': '9',      'Dam': '',                   'DP': '1',  'Cost': '100',    'Weight': '20',   'Space': '0.3333333333', 'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '100',    'Loaded Weight': '20',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Rocket',                      'Drop-Down Name': 'Light Rocket',                                      'Ammo Type': 'Normal',                      'Abbv': 'LR',                          'Effect': '1 inch Radius',       'To-Hit': '9',      'Dam': '1D',                 'DP': '1',  'Cost': '75',     'Weight': '25',   'Space': '0.5',          'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '75',     'Loaded Weight': '25',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Rocket',                      'Drop-Down Name': 'Light Rocket - Armor Piercing',                     'Ammo Type': 'Armor Piercing',              'Abbv': 'LR-AP',                       'Effect': '',                    'To-Hit': '9',      'Dam': '1D+1',               'DP': '1',  'Cost': '112.5',  'Weight': '25',   'Space': '0.5',          'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '112.5',  'Loaded Weight': '25',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Rocket',                      'Drop-Down Name': 'Light Rocket - Incendiary',                         'Ammo Type': 'Incendiary',                  'Abbv': 'LR-Incendiary',               'Effect': '1 inch Radius',       'To-Hit': '9',      'Dam': '1D+1* (2/1)',        'DP': '1',  'Cost': '150',    'Weight': '37.5', 'Space': '0.5',          'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '150',    'Loaded Weight': '37.5', 'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Rocket',                      'Drop-Down Name': 'Light Rocket - Chaff',                              'Ammo Type': 'Chaff',                       'Abbv': 'LR-Chaff',                    'Effect': '1/2 inch x 1',        'To-Hit': '9',      'Dam': '',                   'DP': '1',  'Cost': '70',     'Weight': '25',   'Space': '0.5',          'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '70',     'Loaded Weight': '25',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Rocket',                      'Drop-Down Name': 'Light Rocket - Foam',                               'Ammo Type': 'Foam',                        'Abbv': 'LR-Foam',                     'Effect': '1/2 inch x 1/2 inch', 'To-Hit': '9',      'Dam': '',                   'DP': '1',  'Cost': '37.5',   'Weight': '25',   'Space': '0.5',          'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '37.5',   'Loaded Weight': '25',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Rocket',                      'Drop-Down Name': 'Light Rocket - Smoke',                              'Ammo Type': 'Smoke',                       'Abbv': 'LR-Smoke',                    'Effect': '1/2 inch x 2',        'To-Hit': '9',      'Dam': '',                   'DP': '1',  'Cost': '75',     'Weight': '25',   'Space': '0.5',          'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '75',     'Loaded Weight': '25',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Rocket',                      'Drop-Down Name': 'Light Rocket - Hot Smoke',                          'Ammo Type': 'Hot Smoke',                   'Abbv': 'LR-Hot Smoke',                'Effect': '1/2 inch x 2',        'To-Hit': '9',      'Dam': '',                   'DP': '1',  'Cost': '75',     'Weight': '25',   'Space': '0.5',          'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '75',     'Loaded Weight': '25',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Rocket',                      'Drop-Down Name': 'Light Rocket - Tear Gas',                           'Ammo Type': 'Tear Gas',                    'Abbv': 'LR-Tear Gas',                 'Effect': '1/2 inch x 2',        'To-Hit': '9',      'Dam': '',                   'DP': '1',  'Cost': '150',    'Weight': '25',   'Space': '0.5',          'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '150',    'Loaded Weight': '25',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Medium Rocket',                     'Drop-Down Name': 'Medium Rocket',                                     'Ammo Type': 'Normal',                      'Abbv': 'MR',                          'Effect': '1 inch Radius',       'To-Hit': '9',      'Dam': '2D',                 'DP': '2',  'Cost': '140',    'Weight': '50',   'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '140',    'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Medium Rocket',                     'Drop-Down Name': 'Medium Rocket - Armor Piercing',                    'Ammo Type': 'Armor Piercing',              'Abbv': 'MR-AP',                       'Effect': '',                    'To-Hit': '9',      'Dam': '2D+2',               'DP': '2',  'Cost': '210',    'Weight': '50',   'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '210',    'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Medium Rocket',                     'Drop-Down Name': 'Medium Rocket - Incendiary',                        'Ammo Type': 'Incendiary',                  'Abbv': 'MR-Incendiary',               'Effect': '1 inch Radius',       'To-Hit': '9',      'Dam': '2D+2* (3/2)',        'DP': '2',  'Cost': '280',    'Weight': '75',   'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '280',    'Loaded Weight': '75',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Medium Rocket',                     'Drop-Down Name': 'Medium Rocket - Chaff',                             'Ammo Type': 'Chaff',                       'Abbv': 'MR-Chaff',                    'Effect': '1 x 1',               'To-Hit': '9',      'Dam': '',                   'DP': '2',  'Cost': '135',    'Weight': '50',   'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '135',    'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Medium Rocket',                     'Drop-Down Name': 'Medium Rocket - Foam',                              'Ammo Type': 'Foam',                        'Abbv': 'MR-Foam',                     'Effect': '1 x 1',               'To-Hit': '9',      'Dam': '',                   'DP': '2',  'Cost': '70',     'Weight': '50',   'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '70',     'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Medium Rocket',                     'Drop-Down Name': 'Medium Rocket - Smoke',                             'Ammo Type': 'Smoke',                       'Abbv': 'MR-Smoke',                    'Effect': '1/2 inch x 4',        'To-Hit': '9',      'Dam': '',                   'DP': '2',  'Cost': '140',    'Weight': '50',   'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '140',    'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Medium Rocket',                     'Drop-Down Name': 'Medium Rocket - Hot Smoke',                         'Ammo Type': 'Hot Smoke',                   'Abbv': 'MR-Hot Smoke',                'Effect': '1/2 inch x 4',        'To-Hit': '9',      'Dam': '',                   'DP': '2',  'Cost': '140',    'Weight': '50',   'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '140',    'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Medium Rocket',                     'Drop-Down Name': 'Medium Rocket - Tear Gas',                          'Ammo Type': 'Tear Gas',                    'Abbv': 'MR-Tear Gas',                 'Effect': '1/2 inch x 4',        'To-Hit': '9',      'Dam': '',                   'DP': '2',  'Cost': '280',    'Weight': '50',   'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '280',    'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Rocket',                      'Drop-Down Name': 'Heavy Rocket',                                      'Ammo Type': 'Normal',                      'Abbv': 'HR',                          'Effect': '2 inch Radius',       'To-Hit': '9',      'Dam': '3D',                 'DP': '2',  'Cost': '200',    'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '200',    'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Rocket',                      'Drop-Down Name': 'Heavy Rocket - Armor Piercing',                     'Ammo Type': 'Armor Piercing',              'Abbv': 'HR-AP',                       'Effect': '',                    'To-Hit': '9',      'Dam': '3D+3',               'DP': '2',  'Cost': '300',    'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '300',    'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Rocket',                      'Drop-Down Name': 'Heavy Rocket - Incendiary',                         'Ammo Type': 'Incendiary',                  'Abbv': 'HR-Incendiary',               'Effect': '2 inch Radius',       'To-Hit': '9',      'Dam': '3D+3* (4/3)',        'DP': '2',  'Cost': '400',    'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '400',    'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Rocket',                      'Drop-Down Name': 'Heavy Rocket - Chaff',                              'Ammo Type': 'Chaff',                       'Abbv': 'HR-Chaff',                    'Effect': '1 x 2',               'To-Hit': '9',      'Dam': '',                   'DP': '2',  'Cost': '175',    'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '175',    'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Rocket',                      'Drop-Down Name': 'Heavy Rocket - Foam',                               'Ammo Type': 'Foam',                        'Abbv': 'HR-Foam',                     'Effect': '1 x 2',               'To-Hit': '9',      'Dam': '',                   'DP': '2',  'Cost': '100',    'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '100',    'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Rocket',                      'Drop-Down Name': 'Heavy Rocket - Smoke',                              'Ammo Type': 'Smoke',                       'Abbv': 'HR-Smoke',                    'Effect': '1/2 inch x 6',        'To-Hit': '9',      'Dam': '',                   'DP': '2',  'Cost': '200',    'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '200',    'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Rocket',                      'Drop-Down Name': 'Heavy Rocket - Hot Smoke',                          'Ammo Type': 'Hot Smoke',                   'Abbv': 'HR-Hot Smoke',                'Effect': '1/2 inch x 6',        'To-Hit': '9',      'Dam': '',                   'DP': '2',  'Cost': '200',    'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '200',    'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Rocket',                      'Drop-Down Name': 'Heavy Rocket - Tear Gas',                           'Ammo Type': 'Tear Gas',                    'Abbv': 'HR-Tear Gas',                 'Effect': '1/2 inch x 6',        'To-Hit': '9',      'Dam': '',                   'DP': '2',  'Cost': '400',    'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '400',    'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Super Rocket',                     'Drop-Down Name': '*Super Rocket',                                     'Ammo Type': 'Normal',                      'Abbv': 'SR',                          'Effect': '2 inch Radius',       'To-Hit': '9',      'Dam': '9D',                 'DP': '2',  'Cost': '15000',  'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '15000',  'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Super Rocket',                     'Drop-Down Name': '*Super Rocket - Armor Piercing',                    'Ammo Type': 'Armor Piercing',              'Abbv': 'SR-AP',                       'Effect': '',                    'To-Hit': '9',      'Dam': '9D+9',               'DP': '2',  'Cost': '22500',  'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '22500',  'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Super Rocket',                     'Drop-Down Name': '*Super Rocket - Incendiary',                        'Ammo Type': 'Incendiary',                  'Abbv': 'SR-Incendiary',               'Effect': '2 inch Radius',       'To-Hit': '9',      'Dam': '9D+9* (4/3)',        'DP': '2',  'Cost': '30000',  'Weight': '225',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '30000',  'Loaded Weight': '225',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Super Rocket',                     'Drop-Down Name': '*Super Rocket - Chaff',                             'Ammo Type': 'Chaff',                       'Abbv': 'SR-Chaff',                    'Effect': '2 x 2',               'To-Hit': '9',      'Dam': '',                   'DP': '2',  'Cost': '7500',   'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '7500',   'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Super Rocket',                     'Drop-Down Name': '*Super Rocket - Foam',                              'Ammo Type': 'Foam',                        'Abbv': 'SR-Foam',                     'Effect': '1 x 2',               'To-Hit': '9',      'Dam': '',                   'DP': '2',  'Cost': '7500',   'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '7500',   'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Super Rocket',                     'Drop-Down Name': '*Super Rocket - Smoke',                             'Ammo Type': 'Smoke',                       'Abbv': 'SR-Smoke',                    'Effect': '1/2 inch x 18',       'To-Hit': '9',      'Dam': '',                   'DP': '2',  'Cost': '15000',  'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '15000',  'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Super Rocket',                     'Drop-Down Name': '*Super Rocket - Hot Smoke',                         'Ammo Type': 'Hot Smoke',                   'Abbv': 'SR-Hot Smoke',                'Effect': '1/2 inch x 18',       'To-Hit': '9',      'Dam': '',                   'DP': '2',  'Cost': '15000',  'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '15000',  'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Super Rocket',                     'Drop-Down Name': '*Super Rocket - Tear Gas',                          'Ammo Type': 'Tear Gas',                    'Abbv': 'SR-Tear Gas',                 'Effect': '1/2 inch x 18',       'To-Hit': '9',      'Dam': '',                   'DP': '2',  'Cost': '30000',  'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '30000',  'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Anti-Power Plant Rocket',           'Drop-Down Name': 'Anti-Power Plant Rocket',                           'Ammo Type': 'Normal',                      'Abbv': 'APPR',                        'Effect': '1 inch Radius',       'To-Hit': '9',      'Dam': '1D-1*',              'DP': '1',  'Cost': '500',    'Weight': '40',   'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '500',    'Loaded Weight': '40',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Micromissile Launcher',             'Drop-Down Name': 'Micromissile Launcher',                             'Ammo Type': 'Normal',                      'Abbv': 'MML',                         'Effect': '1 inch Radius',       'To-Hit': '8',      'Dam': '1D',                 'DP': '2',  'Cost': '750',    'Weight': '100',  'Space': '1',            'Shots': '10', 'Shot Cost': '20',    'Shot Weight': '2.5'   ,'Loaded Cost': '950',    'Loaded Weight': '125',  'Mag Cost': '250',   'Mag Weight': '40'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Micromissile Launcher',             'Drop-Down Name': 'Micromissile Launcher - Armor Piercing',            'Ammo Type': 'Armor Piercing',              'Abbv': 'MML-AP',                      'Effect': '',                    'To-Hit': '8',      'Dam': '1D+1',               'DP': '2',  'Cost': '750',    'Weight': '100',  'Space': '1',            'Shots': '10', 'Shot Cost': '30',    'Shot Weight': '2.5'   ,'Loaded Cost': '1050',   'Loaded Weight': '125',  'Mag Cost': '350',   'Mag Weight': '40'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Micromissile Launcher',             'Drop-Down Name': 'Micromissile Launcher - Incendiary',                'Ammo Type': 'Incendiary',                  'Abbv': 'MML-Incendiary',              'Effect': '1 inch Radius',       'To-Hit': '8',      'Dam': '1D+1* (2/1)',        'DP': '2',  'Cost': '750',    'Weight': '100',  'Space': '1',            'Shots': '10', 'Shot Cost': '35',    'Shot Weight': '6'     ,'Loaded Cost': '1100',   'Loaded Weight': '160',  'Mag Cost': '400',   'Mag Weight': '75'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Micromissile Launcher',             'Drop-Down Name': 'Micromissile Launcher - Chaff',                     'Ammo Type': 'Chaff',                       'Abbv': 'MML-Chaff',                   'Effect': '1/2 inch x 1',        'To-Hit': '8',      'Dam': '',                   'DP': '2',  'Cost': '750',    'Weight': '100',  'Space': '1',            'Shots': '10', 'Shot Cost': '15',    'Shot Weight': '2.5'   ,'Loaded Cost': '900',    'Loaded Weight': '125',  'Mag Cost': '200',   'Mag Weight': '40'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Micromissile Launcher',             'Drop-Down Name': 'Micromissile Launcher - Foam',                      'Ammo Type': 'Foam',                        'Abbv': 'MML-Foam',                    'Effect': '1/2 inch x 1/2 inch', 'To-Hit': '8',      'Dam': '',                   'DP': '2',  'Cost': '750',    'Weight': '100',  'Space': '1',            'Shots': '10', 'Shot Cost': '10',    'Shot Weight': '2.5'   ,'Loaded Cost': '850',    'Loaded Weight': '125',  'Mag Cost': '150',   'Mag Weight': '40'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Micromissile Launcher',             'Drop-Down Name': 'Micromissile Launcher - Smoke',                     'Ammo Type': 'Smoke',                       'Abbv': 'MML-Smoke',                   'Effect': '1/2 inch x 2',        'To-Hit': '8',      'Dam': '',                   'DP': '2',  'Cost': '750',    'Weight': '100',  'Space': '1',            'Shots': '10', 'Shot Cost': '20',    'Shot Weight': '2.5'   ,'Loaded Cost': '950',    'Loaded Weight': '125',  'Mag Cost': '250',   'Mag Weight': '40'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Micromissile Launcher',             'Drop-Down Name': 'Micromissile Launcher - Hot Smoke',                 'Ammo Type': 'Hot Smoke',                   'Abbv': 'MML-Hot Smoke',               'Effect': '1/2 inch x 2',        'To-Hit': '8',      'Dam': '',                   'DP': '2',  'Cost': '750',    'Weight': '100',  'Space': '1',            'Shots': '10', 'Shot Cost': '20',    'Shot Weight': '2.5'   ,'Loaded Cost': '950',    'Loaded Weight': '125',  'Mag Cost': '250',   'Mag Weight': '40'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Micromissile Launcher',             'Drop-Down Name': 'Micromissile Launcher - Tear Gas',                  'Ammo Type': 'Tear Gas',                    'Abbv': 'MML-Tear Gas',                'Effect': '1/2 inch x 2',        'To-Hit': '8',      'Dam': '',                   'DP': '2',  'Cost': '1500',   'Weight': '100',  'Space': '1',            'Shots': '10', 'Shot Cost': '40',    'Shot Weight': '2.5'   ,'Loaded Cost': '1900',   'Loaded Weight': '125',  'Mag Cost': '450',   'Mag Weight': '40'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Rocket Launcher',                   'Drop-Down Name': 'Rocket Launcher',                                   'Ammo Type': 'Normal',                      'Abbv': 'RL',                          'Effect': '2 inch Radius',       'To-Hit': '8',      'Dam': '2D',                 'DP': '2',  'Cost': '1000',   'Weight': '200',  'Space': '2',            'Shots': '10', 'Shot Cost': '35',    'Shot Weight': '5'     ,'Loaded Cost': '1350',   'Loaded Weight': '250',  'Mag Cost': '400',   'Mag Weight': '65'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Rocket Launcher',                   'Drop-Down Name': 'Rocket Launcher - Armor Piercing',                  'Ammo Type': 'Armor Piercing',              'Abbv': 'RL-AP',                       'Effect': '',                    'To-Hit': '8',      'Dam': '2D+2',               'DP': '2',  'Cost': '1000',   'Weight': '200',  'Space': '2',            'Shots': '10', 'Shot Cost': '53',    'Shot Weight': '5'     ,'Loaded Cost': '1525',   'Loaded Weight': '250',  'Mag Cost': '575',   'Mag Weight': '65'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Rocket Launcher',                   'Drop-Down Name': 'Rocket Launcher - Incendiary',                      'Ammo Type': 'Incendiary',                  'Abbv': 'RL-Incendiary',               'Effect': '2 inch Radius',       'To-Hit': '8',      'Dam': '2D+2* (3/2)',        'DP': '2',  'Cost': '1000',   'Weight': '200',  'Space': '2',            'Shots': '10', 'Shot Cost': '60',    'Shot Weight': '11'    ,'Loaded Cost': '1600',   'Loaded Weight': '310',  'Mag Cost': '650',   'Mag Weight': '125'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Rocket Launcher',                   'Drop-Down Name': 'Rocket Launcher - Chaff',                           'Ammo Type': 'Chaff',                       'Abbv': 'RL-Chaff',                    'Effect': '1 x 1',               'To-Hit': '8',      'Dam': '',                   'DP': '2',  'Cost': '1000',   'Weight': '200',  'Space': '2',            'Shots': '10', 'Shot Cost': '30',    'Shot Weight': '5'     ,'Loaded Cost': '1300',   'Loaded Weight': '250',  'Mag Cost': '350',   'Mag Weight': '65'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Rocket Launcher',                   'Drop-Down Name': 'Rocket Launcher - Foam',                            'Ammo Type': 'Foam',                        'Abbv': 'RL-Foam',                     'Effect': '1 x 1',               'To-Hit': '8',      'Dam': '',                   'DP': '2',  'Cost': '1000',   'Weight': '200',  'Space': '2',            'Shots': '10', 'Shot Cost': '18',    'Shot Weight': '5'     ,'Loaded Cost': '1175',   'Loaded Weight': '250',  'Mag Cost': '225',   'Mag Weight': '65'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Rocket Launcher',                   'Drop-Down Name': 'Rocket Launcher - Smoke',                           'Ammo Type': 'Smoke',                       'Abbv': 'RL-Smoke',                    'Effect': '1/2 inch x 4',        'To-Hit': '8',      'Dam': '',                   'DP': '2',  'Cost': '1000',   'Weight': '200',  'Space': '2',            'Shots': '10', 'Shot Cost': '35',    'Shot Weight': '5'     ,'Loaded Cost': '1350',   'Loaded Weight': '250',  'Mag Cost': '400',   'Mag Weight': '65'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Rocket Launcher',                   'Drop-Down Name': 'Rocket Launcher - Hot Smoke',                       'Ammo Type': 'Hot Smoke',                   'Abbv': 'RL-Hot Smoke',                'Effect': '1/2 inch x 4',        'To-Hit': '8',      'Dam': '',                   'DP': '2',  'Cost': '1000',   'Weight': '200',  'Space': '2',            'Shots': '10', 'Shot Cost': '35',    'Shot Weight': '5'     ,'Loaded Cost': '1350',   'Loaded Weight': '250',  'Mag Cost': '400',   'Mag Weight': '65'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Rocket Launcher',                   'Drop-Down Name': 'Rocket Launcher - Tear Gas',                        'Ammo Type': 'Tear Gas',                    'Abbv': 'RL-Tear Gas',                 'Effect': '1/2 inch x 4',        'To-Hit': '8',      'Dam': '',                   'DP': '2',  'Cost': '1000',   'Weight': '200',  'Space': '2',            'Shots': '10', 'Shot Cost': '70',    'Shot Weight': '5'     ,'Loaded Cost': '1700',   'Loaded Weight': '250',  'Mag Cost': '750',   'Mag Weight': '65'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Rocket Launcher',                   'Drop-Down Name': 'Rocket Launcher - Flare Round',                     'Ammo Type': 'Flare Round',                 'Abbv': 'RL w/Flare',                  'Effect': '0',                   'To-Hit': '10',     'Dam': '1D-2',               'DP': '2',  'Cost': '1000',   'Weight': '200',  'Space': '2',            'Shots': '10', 'Shot Cost': '20',    'Shot Weight': '5'     ,'Loaded Cost': '1200',   'Loaded Weight': '250',  'Mag Cost': '250',   'Mag Weight': '65'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Multi-Fire Rocket Pod',             'Drop-Down Name': 'Multi-Fire Rocket Pod',                             'Ammo Type': 'Normal',                      'Abbv': 'MFR',                         'Effect': '2 inch Radius',       'To-Hit': '9',      'Dam': '1D/rocket (6)',      'DP': '3',  'Cost': '450',    'Weight': '150',  'Space': '2',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '450',    'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Multi-Fire Rocket Pod',             'Drop-Down Name': 'Multi-Fire Rocket Pod - Armor Piercing',            'Ammo Type': 'Armor Piercing',              'Abbv': 'MFR-AP',                      'Effect': '',                    'To-Hit': '9',      'Dam': '1D+1/rocket (6D+6)', 'DP': '3',  'Cost': '675',    'Weight': '150',  'Space': '2',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '675',    'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Multi-Fire Rocket Pod',             'Drop-Down Name': 'Multi-Fire Rocket Pod - Foam',                      'Ammo Type': 'Foam',                        'Abbv': 'MFR-Foam',                    'Effect': '1/2 inch x 1/2 inch', 'To-Hit': '9',      'Dam': '',                   'DP': '3',  'Cost': '225',    'Weight': '150',  'Space': '2',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '225',    'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Multi-Fire Rocket Pod',             'Drop-Down Name': 'Multi-Fire Rocket Pod - Smoke',                     'Ammo Type': 'Smoke',                       'Abbv': 'MFR-Smoke',                   'Effect': '1/2 inch x 2',        'To-Hit': '9',      'Dam': '',                   'DP': '3',  'Cost': '450',    'Weight': '150',  'Space': '2',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '450',    'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Multi-Fire Rocket Pod',             'Drop-Down Name': 'Multi-Fire Rocket Pod - Hot Smoke',                 'Ammo Type': 'Hot Smoke',                   'Abbv': 'MFR-Hot Smoke',               'Effect': '1/2 inch x 2',        'To-Hit': '9',      'Dam': '',                   'DP': '3',  'Cost': '450',    'Weight': '150',  'Space': '2',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '450',    'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Multi-Fire Rocket Pod',             'Drop-Down Name': 'Multi-Fire Rocket Pod - Tear Gas',                  'Ammo Type': 'Tear Gas',                    'Abbv': 'MFR-Tear Gas',                'Effect': '1/2 inch x 2',        'To-Hit': '9',      'Dam': '',                   'DP': '3',  'Cost': '900',    'Weight': '150',  'Space': '2',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '900',    'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Variable-Fire Rocket Pod',          'Drop-Down Name': 'Variable-Fire Rocket Pod',                          'Ammo Type': 'Normal',                      'Abbv': 'VFRP',                        'Effect': '2 inch Radius',       'To-Hit': '9',      'Dam': '1D per rocket',      'DP': '5',  'Cost': '2000',   'Weight': '200',  'Space': '3',            'Shots': '30', 'Shot Cost': '35',    'Shot Weight': '7.5'   ,'Loaded Cost': '3050',   'Loaded Weight': '425',  'Mag Cost': '1100',  'Mag Weight': '240'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Variable-Fire Rocket Pod',          'Drop-Down Name': 'Variable-Fire Rocket Pod - Armor Piercing',         'Ammo Type': 'Armor Piercing',              'Abbv': 'VFRP-AP',                     'Effect': '',                    'To-Hit': '9',      'Dam': '1D+1 per rocket',    'DP': '5',  'Cost': '2000',   'Weight': '200',  'Space': '3',            'Shots': '30', 'Shot Cost': '53',    'Shot Weight': '7.5'   ,'Loaded Cost': '3575',   'Loaded Weight': '425',  'Mag Cost': '1625',  'Mag Weight': '240'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Variable-Fire Rocket Pod',          'Drop-Down Name': 'Variable-Fire Rocket Pod - Chaff',                  'Ammo Type': 'Chaff',                       'Abbv': 'VFRP-Chaff',                  'Effect': '1/2 inch x 1',        'To-Hit': '9',      'Dam': '',                   'DP': '5',  'Cost': '2000',   'Weight': '200',  'Space': '3',            'Shots': '30', 'Shot Cost': '30',    'Shot Weight': '7.5'   ,'Loaded Cost': '2900',   'Loaded Weight': '425',  'Mag Cost': '950',   'Mag Weight': '240'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Variable-Fire Rocket Pod',          'Drop-Down Name': 'Variable-Fire Rocket Pod - Foam',                   'Ammo Type': 'Foam',                        'Abbv': 'VFRP-Foam',                   'Effect': '1/2 inch x 1/2 inch', 'To-Hit': '9',      'Dam': '',                   'DP': '5',  'Cost': '2000',   'Weight': '200',  'Space': '3',            'Shots': '30', 'Shot Cost': '18',    'Shot Weight': '7.5'   ,'Loaded Cost': '2525',   'Loaded Weight': '425',  'Mag Cost': '575',   'Mag Weight': '240'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Variable-Fire Rocket Pod',          'Drop-Down Name': 'Variable-Fire Rocket Pod - Smoke',                  'Ammo Type': 'Smoke',                       'Abbv': 'VFRP-Smoke',                  'Effect': '1/2 inch x 2',        'To-Hit': '9',      'Dam': '',                   'DP': '5',  'Cost': '2000',   'Weight': '200',  'Space': '3',            'Shots': '30', 'Shot Cost': '35',    'Shot Weight': '7.5'   ,'Loaded Cost': '3050',   'Loaded Weight': '425',  'Mag Cost': '1100',  'Mag Weight': '240'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Variable-Fire Rocket Pod',          'Drop-Down Name': 'Variable-Fire Rocket Pod - Hot Smoke',              'Ammo Type': 'Hot Smoke',                   'Abbv': 'VFRP-Hot Smoke',              'Effect': '1/2 inch x 2',        'To-Hit': '9',      'Dam': '',                   'DP': '5',  'Cost': '2000',   'Weight': '200',  'Space': '3',            'Shots': '30', 'Shot Cost': '35',    'Shot Weight': '7.5'   ,'Loaded Cost': '3050',   'Loaded Weight': '425',  'Mag Cost': '1100',  'Mag Weight': '240'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Variable-Fire Rocket Pod',          'Drop-Down Name': 'Variable-Fire Rocket Pod - Tear Gas',               'Ammo Type': 'Tear Gas',                    'Abbv': 'VFRP-Tear Gas',               'Effect': '1/2 inch x 2',        'To-Hit': '9',      'Dam': '',                   'DP': '5',  'Cost': '2000',   'Weight': '200',  'Space': '3',            'Shots': '30', 'Shot Cost': '70',    'Shot Weight': '7.5'   ,'Loaded Cost': '4100',   'Loaded Weight': '425',  'Mag Cost': '2150',  'Mag Weight': '240'}
        self.weapons_rockets_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '',                                  'Drop-Down Name': 'MISSILES',                                          'Ammo Type': '',                            'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '0',      'Weight': '0',     'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Surface-to-Air Missile',            'Drop-Down Name': 'Surface-to-Air Missile',                            'Ammo Type': 'Normal',                      'Abbv': 'SAM',                         'Effect': '2 inch Radius',       'To-Hit': '6/11',   'Dam': '4D',                 'DP': '3',  'Cost': '500',    'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '500',    'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Surface-to-Air Missile',            'Drop-Down Name': 'Surface-to-Air Missile - Armor Piercing',           'Ammo Type': 'Armor Piercing',              'Abbv': 'SAM-AP',                      'Effect': '2 inch Radius',       'To-Hit': '6/11',   'Dam': '4D+4',               'DP': '3',  'Cost': '750',    'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '750',    'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Surface-to-Air Missile',            'Drop-Down Name': 'Surface-to-Air Missile - HARM',                     'Ammo Type': 'HARM',                        'Abbv': 'SAM-HARM',                    'Effect': '2 inch Radius',       'To-Hit': '6/11',   'Dam': '4D',                 'DP': '3',  'Cost': '600',    'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '600',    'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Surface-to-Air Missile',            'Drop-Down Name': 'Surface-to-Air Missile - AP HARM',                  'Ammo Type': 'AP HARM',                     'Abbv': 'SAM-AP HARM',                 'Effect': '2 inch Radius',       'To-Hit': '6/11',   'Dam': '4D+4',               'DP': '3',  'Cost': '850',    'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '850',    'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Surface-to-Air Missile',            'Drop-Down Name': 'Surface-to-Air Missile - Stealth',                  'Ammo Type': 'Stealth',                     'Abbv': 'SAM Stealth',                 'Effect': '2 inch Radius',       'To-Hit': '6/11',   'Dam': '4D',                 'DP': '3',  'Cost': '500',    'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '500',    'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Surface-to-Air Missile',            'Drop-Down Name': 'Surface-to-Air Missile - AP Stealth',               'Ammo Type': 'AP Stealth',                  'Abbv': 'SAM-AP Stealth',              'Effect': '2 inch Radius',       'To-Hit': '6/11',   'Dam': '4D+4',               'DP': '3',  'Cost': '750',    'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '750',    'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Surface-to-Air Missile',            'Drop-Down Name': 'Surface-to-Air Missile - HARM Stealth',             'Ammo Type': 'HARM Stealth',                'Abbv': 'SAM-HARM Stealth',            'Effect': '2 inch Radius',       'To-Hit': '6/11',   'Dam': '4D',                 'DP': '3',  'Cost': '600',    'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '600',    'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Surface-to-Air Missile',            'Drop-Down Name': 'Surface-to-Air Missile - AP HARM Stealth',          'Ammo Type': 'AP HARM Stealth',             'Abbv': 'SAM-AP HARM Stealth',         'Effect': '2 inch Radius',       'To-Hit': '6/11',   'Dam': '4D+4',               'DP': '3',  'Cost': '850',    'Weight': '150',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '850',    'Loaded Weight': '150',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile',                               'Ammo Type': 'Normal',                      'Abbv': 'WGM',                         'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '3D',                 'DP': '2',  'Cost': '2000',   'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '2000',   'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - Armor Piercing',              'Ammo Type': 'Armor Piercing',              'Abbv': 'WGM-AP',                      'Effect': '',                    'To-Hit': '6',      'Dam': '3D+3',               'DP': '2',  'Cost': '3000',   'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '3000',   'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - HARM',                        'Ammo Type': 'HARM',                        'Abbv': 'WGM-HARM',                    'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '3D',                 'DP': '2',  'Cost': '2100',   'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '2100',   'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - Long Range',                  'Ammo Type': 'Long Range',                  'Abbv': 'WGM-LR',                      'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '3D',                 'DP': '2',  'Cost': '4000',   'Weight': '200',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '4000',   'Loaded Weight': '200',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - Long Range High Speed',       'Ammo Type': 'Long Range High Speed',       'Abbv': 'WGM-LRHS',                    'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '3D',                 'DP': '2',  'Cost': '8000',   'Weight': '200',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '8000',   'Loaded Weight': '200',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - AP HARM',                     'Ammo Type': 'AP HARM',                     'Abbv': 'WGM-AP HARM',                 'Effect': '',                    'To-Hit': '6',      'Dam': '3D+3',               'DP': '2',  'Cost': '3100',   'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '3100',   'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - AP LR',                       'Ammo Type': 'AP LR',                       'Abbv': 'WGM-AP LR',                   'Effect': '',                    'To-Hit': '6',      'Dam': '3D+3',               'DP': '2',  'Cost': '6000',   'Weight': '200',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '6000',   'Loaded Weight': '200',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - AP LRHS',                     'Ammo Type': 'AP LRHS',                     'Abbv': 'WGM-AP LRHS',                 'Effect': '',                    'To-Hit': '6',      'Dam': '3D+3',               'DP': '2',  'Cost': '12000',  'Weight': '200',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '12000',  'Loaded Weight': '2000', 'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - AP HARM LR',                  'Ammo Type': 'AP HARM LR',                  'Abbv': 'WGM-AP HARM LR',              'Effect': '',                    'To-Hit': '6',      'Dam': '3D+3',               'DP': '2',  'Cost': '6100',   'Weight': '200',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '6100',   'Loaded Weight': '200',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - AP HARM LRHS',                'Ammo Type': 'AP HARM LRHS',                'Abbv': 'WGM-AP HARM LRHS',            'Effect': '',                    'To-Hit': '6',      'Dam': '3D+3',               'DP': '2',  'Cost': '12100',  'Weight': '200',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '12100',  'Loaded Weight': '2000', 'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - Stealth',                     'Ammo Type': 'Stealth',                     'Abbv': 'WGM-Stealth',                 'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '3D',                 'DP': '2',  'Cost': '5000',   'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '5000',   'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - Stealth AP',                  'Ammo Type': 'Stealth AP',                  'Abbv': 'WGM-Stealth AP',              'Effect': '',                    'To-Hit': '6',      'Dam': '3D+3',               'DP': '2',  'Cost': '7500',   'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '7500',   'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - Stealth HARM',                'Ammo Type': 'Stealth HARM',                'Abbv': 'WGM-Stealth HARM',            'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '3D',                 'DP': '2',  'Cost': '5100',   'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '5100',   'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - Stealth LR',                  'Ammo Type': 'Stealth LR',                  'Abbv': 'WGM-Stealth LR',              'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '3D',                 'DP': '2',  'Cost': '10000',  'Weight': '200',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '10000',  'Loaded Weight': '200',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - Stealth LRHS',                'Ammo Type': 'Stealth LRHS',                'Abbv': 'WGM-Stealth LRHS',            'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '3D',                 'DP': '2',  'Cost': '20000',  'Weight': '200',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '20000',  'Loaded Weight': '200',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - Stealth AP HARM',             'Ammo Type': 'Stealth AP HARM',             'Abbv': 'WGM-Stealth AP HARM',         'Effect': '',                    'To-Hit': '6',      'Dam': '3D+3',               'DP': '2',  'Cost': '7600',   'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '7600',   'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - Stealth AP LR',               'Ammo Type': 'Stealth AP LR',               'Abbv': 'WGM-Stealth AP LR',           'Effect': '',                    'To-Hit': '6',      'Dam': '3D+3',               'DP': '2',  'Cost': '15000',  'Weight': '200',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '15000',  'Loaded Weight': '200',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - Stealth AP LRHS',             'Ammo Type': 'Stealth AP LRHS',             'Abbv': 'WGM-Stealth AP LRHS',         'Effect': '',                    'To-Hit': '6',      'Dam': '3D+3',               'DP': '2',  'Cost': '30000',  'Weight': '200',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '30000',  'Loaded Weight': '2000', 'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - Stealth AP HARM LR',          'Ammo Type': 'Stealth AP HARM LR',          'Abbv': 'WGM-Stealth AP HARM LR',      'Effect': '',                    'To-Hit': '6',      'Dam': '3D+3',               'DP': '2',  'Cost': '15100',  'Weight': '200',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '15100',  'Loaded Weight': '200',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Wire-Guided Missile',               'Drop-Down Name': 'Wire-Guided Missile - Stealth AP HARM LRHS',        'Ammo Type': 'Stealth AP HARM LRHS',        'Abbv': 'WGM-Stealth AP HARM LRHS',    'Effect': '',                    'To-Hit': '6',      'Dam': '3D+3',               'DP': '2',  'Cost': '30100',  'Weight': '200',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '30100',  'Loaded Weight': '2000', 'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_missiles_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '',                                  'Drop-Down Name': 'ENERGY WEAPONS',                                    'Ammo Type': '',                            'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '0',      'Weight': '0',     'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Targeting Laser',                   'Drop-Down Name': 'Targeting Laser',                                   'Ammo Type': 'Normal',                      'Abbv': 'TL',                          'Effect': '0',                   'To-Hit': '6',      'Dam': '0',                  'DP': '1',  'Cost': '1000',   'Weight': '50',   'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '1000',   'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Targeting Laser',                   'Drop-Down Name': 'Targeting Laser - Infared',                         'Ammo Type': 'Infared',                     'Abbv': 'IR-TL',                       'Effect': '0',                   'To-Hit': '6',      'Dam': '0',                  'DP': '1',  'Cost': '2000',   'Weight': '50',   'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '2000',   'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Targeting Laser',                   'Drop-Down Name': 'Targeting Laser - Blue-Green',                      'Ammo Type': 'Blue-Green',                  'Abbv': 'BG-TL',                       'Effect': '0',                   'To-Hit': '6',      'Dam': '0',                  'DP': '1',  'Cost': '1250',   'Weight': '50',   'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '1250',   'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Targeting Laser',                   'Drop-Down Name': 'Targeting Laser - Pulse',                           'Ammo Type': 'Pulse',                       'Abbv': 'Pulse-TL',                    'Effect': '0',                   'To-Hit': '6',      'Dam': '0',                  'DP': '1',  'Cost': '1500',   'Weight': '50',   'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '1500',   'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Military Targeting Laser',         'Drop-Down Name': '*Military Targeting Laser',                         'Ammo Type': 'Normal',                      'Abbv': 'MTL',                         'Effect': '0',                   'To-Hit': '6',      'Dam': '0',                  'DP': '1',  'Cost': '15000',  'Weight': '50',   'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '15000',  'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Military Targeting Laser',         'Drop-Down Name': '*Military Targeting Laser - Infared',               'Ammo Type': 'Infared',                     'Abbv': 'IR-MTL',                      'Effect': '0',                   'To-Hit': '6',      'Dam': '0',                  'DP': '1',  'Cost': '30000',  'Weight': '50',   'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '30000',  'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Military Targeting Laser',         'Drop-Down Name': '*Military Targeting Laser - Blue-Green',            'Ammo Type': 'Blue-Green',                  'Abbv': 'BG-MTL',                      'Effect': '0',                   'To-Hit': '6',      'Dam': '0',                  'DP': '1',  'Cost': '18750',  'Weight': '50',   'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '18750',  'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Military Targeting Laser',         'Drop-Down Name': '*Military Targeting Laser - Pulse',                 'Ammo Type': 'Pulse',                       'Abbv': 'Pulse-MTL',                   'Effect': '0',                   'To-Hit': '6',      'Dam': '0',                  'DP': '1',  'Cost': '22500',  'Weight': '50',   'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '22500',  'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Laser',                       'Drop-Down Name': 'Light Laser',                                       'Ammo Type': 'Normal',                      'Abbv': 'LL',                          'Effect': 'Area',                'To-Hit': '6',      'Dam': '1D (0/0)',           'DP': '2',  'Cost': '3000',   'Weight': '200',  'Space': '1',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '3000',   'Loaded Weight': '200',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Laser',                       'Drop-Down Name': 'Light Laser - Infared',                             'Ammo Type': 'Infared',                     'Abbv': 'IR-LL',                       'Effect': 'Area',                'To-Hit': '6',      'Dam': '1D* (0/0)',          'DP': '2',  'Cost': '6000',   'Weight': '200',  'Space': '1',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '6000',   'Loaded Weight': '200',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Laser',                       'Drop-Down Name': 'Light Laser - Blue-Green',                          'Ammo Type': 'Blue-Green',                  'Abbv': 'BG-LL',                       'Effect': 'Area',                'To-Hit': '6',      'Dam': '1D (0/0)',           'DP': '2',  'Cost': '3750',   'Weight': '200',  'Space': '1',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '3750',   'Loaded Weight': '200',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Laser',                       'Drop-Down Name': 'Light Laser - Pulse',                               'Ammo Type': 'Pulse',                       'Abbv': 'Pulse-LL',                    'Effect': 'Area',                'To-Hit': '6',      'Dam': '1D+1 (0/0)',         'DP': '2',  'Cost': '4500',   'Weight': '200',  'Space': '1',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '4500',   'Loaded Weight': '200',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Medium Laser',                      'Drop-Down Name': 'Medium Laser',                                      'Ammo Type': 'Normal',                      'Abbv': 'ML',                          'Effect': 'Area',                'To-Hit': '6',      'Dam': '2D (1/0)',           'DP': '2',  'Cost': '5500',   'Weight': '350',  'Space': '2',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '5500',   'Loaded Weight': '350',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Medium Laser',                      'Drop-Down Name': 'Medium Laser - Infared',                            'Ammo Type': 'Infared',                     'Abbv': 'IR-ML',                       'Effect': 'Area',                'To-Hit': '6',      'Dam': '2D* (1/0)',          'DP': '2',  'Cost': '11000',  'Weight': '350',  'Space': '2',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '11000',  'Loaded Weight': '350',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Medium Laser',                      'Drop-Down Name': 'Medium Laser - Blue-Green',                         'Ammo Type': 'Blue-Green',                  'Abbv': 'BG-ML',                       'Effect': 'Area',                'To-Hit': '6',      'Dam': '2D (1/0)',           'DP': '2',  'Cost': '6875',   'Weight': '350',  'Space': '2',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '6875',   'Loaded Weight': '350',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Medium Laser',                      'Drop-Down Name': 'Medium Laser - Pulse',                              'Ammo Type': 'Pulse',                       'Abbv': 'Pulse-ML',                    'Effect': 'Area',                'To-Hit': '6',      'Dam': '2D+2 (1/0)',         'DP': '2',  'Cost': '8250',   'Weight': '350',  'Space': '2',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '8250',   'Loaded Weight': '350',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Laser',                             'Drop-Down Name': 'Laser',                                             'Ammo Type': 'Normal',                      'Abbv': 'L',                           'Effect': 'Area',                'To-Hit': '6',      'Dam': '3D (1/0)',           'DP': '2',  'Cost': '8000',   'Weight': '500',  'Space': '2',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '8000',   'Loaded Weight': '500',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Laser',                             'Drop-Down Name': 'Laser - Infared',                                   'Ammo Type': 'Infared',                     'Abbv': 'IR-L',                        'Effect': 'Area',                'To-Hit': '6',      'Dam': '3D* (1/0)',          'DP': '2',  'Cost': '16000',  'Weight': '500',  'Space': '2',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '16000',  'Loaded Weight': '500',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Laser',                             'Drop-Down Name': 'Laser - Blue-Green',                                'Ammo Type': 'Blue-Green',                  'Abbv': 'BG-L',                        'Effect': 'Area',                'To-Hit': '6',      'Dam': '3D (1/0)',           'DP': '2',  'Cost': '10000',  'Weight': '500',  'Space': '2',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '10000',  'Loaded Weight': '500',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Laser',                             'Drop-Down Name': 'Laser - Pulse',                                     'Ammo Type': 'Pulse',                       'Abbv': 'Pulse-L',                     'Effect': 'Area',                'To-Hit': '6',      'Dam': '3D+3 (1/0)',         'DP': '2',  'Cost': '12000',  'Weight': '500',  'Space': '2',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '12000',  'Loaded Weight': '500',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Twin Laser',                        'Drop-Down Name': 'Twin Laser',                                        'Ammo Type': 'Normal',                      'Abbv': 'TwL',                         'Effect': 'Area',                'To-Hit': '6',      'Dam': '2D+6 (1/0)',         'DP': '3',  'Cost': '10000',  'Weight': '750',  'Space': '2',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '10000',  'Loaded Weight': '750',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Twin Laser',                        'Drop-Down Name': 'Twin Laser - Infared',                              'Ammo Type': 'Infared',                     'Abbv': 'IR-TwL',                      'Effect': 'Area',                'To-Hit': '6',      'Dam': '2D+6* (1/0)',        'DP': '3',  'Cost': '20000',  'Weight': '750',  'Space': '2',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '20000',  'Loaded Weight': '750',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Twin Laser',                        'Drop-Down Name': 'Twin Laser - Blue-Green',                           'Ammo Type': 'Blue-Green',                  'Abbv': 'BG-TwL',                      'Effect': 'Area',                'To-Hit': '6',      'Dam': '2D+6 (1/0)',         'DP': '3',  'Cost': '12500',  'Weight': '750',  'Space': '2',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '12500',  'Loaded Weight': '750',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Twin Laser',                        'Drop-Down Name': 'Twin Laser - Pulse',                                'Ammo Type': 'Pulse',                       'Abbv': 'Pulse-TwL',                   'Effect': 'Area',                'To-Hit': '6',      'Dam': '2D+8 (1/0)',         'DP': '3',  'Cost': '15000',  'Weight': '750',  'Space': '2',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '15000',  'Loaded Weight': '750',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Laser',                       'Drop-Down Name': 'Heavy Laser',                                       'Ammo Type': 'Normal',                      'Abbv': 'HL',                          'Effect': 'Area',                'To-Hit': '6',      'Dam': '4D (2/0)',           'DP': '2',  'Cost': '12000',  'Weight': '1000', 'Space': '3',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '12000',  'Loaded Weight': '1000', 'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Laser',                       'Drop-Down Name': 'Heavy Laser - Infared',                             'Ammo Type': 'Infared',                     'Abbv': 'IR-HL',                       'Effect': 'Area',                'To-Hit': '6',      'Dam': '4D* (2/0)',          'DP': '2',  'Cost': '24000',  'Weight': '1000', 'Space': '3',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '24000',  'Loaded Weight': '1000', 'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Laser',                       'Drop-Down Name': 'Heavy Laser - Blue-Green',                          'Ammo Type': 'Blue-Green',                  'Abbv': 'BG-HL',                       'Effect': 'Area',                'To-Hit': '6',      'Dam': '4D* (2/0)',          'DP': '2',  'Cost': '15000',  'Weight': '1000', 'Space': '3',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '15000',  'Loaded Weight': '1000', 'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Laser',                       'Drop-Down Name': 'Heavy Laser - Pulse',                               'Ammo Type': 'Pulse',                       'Abbv': 'Pulse-HL',                    'Effect': 'Area',                'To-Hit': '6',      'Dam': '4D+4 (2/0)',         'DP': '2',  'Cost': '18000',  'Weight': '1000', 'Space': '3',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '18000',  'Loaded Weight': '1000', 'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'X-Ray Laser',                       'Drop-Down Name': 'X-Ray Laser',                                       'Ammo Type': 'Normal',                      'Abbv': 'XL',                          'Effect': 'Area',                'To-Hit': '7',      'Dam': '4D',                 'DP': '3',  'Cost': '15000',  'Weight': '750',  'Space': '3',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '15000',  'Loaded Weight': '750',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'X-Ray Laser',                       'Drop-Down Name': 'X-Ray Laser - Pulse',                               'Ammo Type': 'Pulse',                       'Abbv': 'Pulse-XL',                    'Effect': 'Area',                'To-Hit': '7',      'Dam': '4D+4',               'DP': '3',  'Cost': '22500',  'Weight': '750',  'Space': '3',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '22500',  'Loaded Weight': '750',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy X-Ray Laser',                 'Drop-Down Name': 'Heavy X-Ray Laser',                                 'Ammo Type': 'Normal',                      'Abbv': 'HXL',                         'Effect': 'Area',                'To-Hit': '7',      'Dam': '5D',                 'DP': '3',  'Cost': '20000',  'Weight': '1500', 'Space': '5',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '20000',  'Loaded Weight': '1500', 'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy X-Ray Laser',                 'Drop-Down Name': 'Heavy X-Ray Laser - Pulse',                         'Ammo Type': 'Pulse',                       'Abbv': 'Pulse-HXL',                   'Effect': 'Area',                'To-Hit': '7',      'Dam': '5D+5',               'DP': '3',  'Cost': '30000',  'Weight': '1500', 'Space': '5',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '30000',  'Loaded Weight': '1500', 'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Sonic Cannon',                      'Drop-Down Name': 'Sonic Cannon - Light',                              'Ammo Type': 'Light',                       'Abbv': 'LSC',                         'Effect': 'Area',                'To-Hit': '6',      'Dam': '1D',                 'DP': '2',  'Cost': '3500',   'Weight': '450',  'Space': '1',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '3500',   'Loaded Weight': '450',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Sonic Cannon',                      'Drop-Down Name': 'Sonic Cannon',                                      'Ammo Type': 'Normal',                      'Abbv': 'SC',                          'Effect': 'Area',                'To-Hit': '6',      'Dam': '2D',                 'DP': '3',  'Cost': '6100',   'Weight': '800',  'Space': '3',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '6100',   'Loaded Weight': '800',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Sonic Cannon',                      'Drop-Down Name': 'Sonic Cannon - Heavy',                              'Ammo Type': 'Heavy',                       'Abbv': 'HSC',                         'Effect': 'Area',                'To-Hit': '6',      'Dam': '3D',                 'DP': '4',  'Cost': '9600',   'Weight': '1100', 'Space': '5',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '9600',   'Loaded Weight': '1100', 'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Sonic Cannon',                     'Drop-Down Name': '*Sonic Cannon - Military',                          'Ammo Type': 'Military',                    'Abbv': 'MSC',                         'Effect': 'Area',                'To-Hit': '6',      'Dam': '6D',                 'DP': '6',  'Cost': '22000',  'Weight': '2000', 'Space': '8',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '22000',  'Loaded Weight': '2000', 'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Tight Beam Sonic Cannon',           'Drop-Down Name': 'Tight Beam Sonic Cannon - Light',                   'Ammo Type': 'Light',                       'Abbv': 'TBMLSC',                      'Effect': 'Area',                'To-Hit': '6',      'Dam': '1D',                 'DP': '2',  'Cost': '7000',   'Weight': '450',  'Space': '1',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '3500',   'Loaded Weight': '450',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Tight Beam Sonic Cannon',           'Drop-Down Name': 'Tight Beam Sonic Cannon',                           'Ammo Type': 'Normal',                      'Abbv': 'TBMSC',                       'Effect': 'Area',                'To-Hit': '6',      'Dam': '2D',                 'DP': '3',  'Cost': '12200',  'Weight': '800',  'Space': '3',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '6100',   'Loaded Weight': '800',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Tight Beam Sonic Cannon',           'Drop-Down Name': 'Tight Beam Sonic Cannon - Heavy',                   'Ammo Type': 'Heavy',                       'Abbv': 'TBMHSC',                      'Effect': 'Area',                'To-Hit': '6',      'Dam': '3D',                 'DP': '4',  'Cost': '19200',  'Weight': '1100', 'Space': '5',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '9600',   'Loaded Weight': '1100', 'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Tight Beam Sonic Cannon',          'Drop-Down Name': '*Tight Beam Sonic Cannon - Military',               'Ammo Type': 'Military',                    'Abbv': 'TBMMSC',                      'Effect': 'Area',                'To-Hit': '6',      'Dam': '6D',                 'DP': '6',  'Cost': '44000',  'Weight': '2000', 'Space': '8',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '22000',  'Loaded Weight': '2000', 'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_energy_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '',                                  'Drop-Down Name': 'FLAMETHROWERS',                                     'Ammo Type': '',                            'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '0',      'Weight': '0',     'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_flamethrower_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Flamethrower',                'Drop-Down Name': 'Light Flamethrower',                                'Ammo Type': 'Normal',                      'Abbv': 'LFT',                         'Effect': 'Area;Max 5',          'To-Hit': '6',      'Dam': '1D-2 (2/3)',         'DP': '1',  'Cost': '350',    'Weight': '250',  'Space': '1',            'Shots': '10', 'Shot Cost': '15',    'Shot Weight': '3'     ,'Loaded Cost': '500',    'Loaded Weight': '280',  'Mag Cost': '200',   'Mag Weight': '45'}
        self.weapons_flamethrower_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Light Flamethrower',                'Drop-Down Name': 'Light Flamethrower - High-Temp',                    'Ammo Type': 'High-Temp',                   'Abbv': 'LFT w/Hi-Temp',               'Effect': 'Area;Max 5',          'To-Hit': '6',      'Dam': '1D (3/1)',           'DP': '1',  'Cost': '350',    'Weight': '250',  'Space': '1',            'Shots': '10', 'Shot Cost': '60',    'Shot Weight': '4.5'   ,'Loaded Cost': '950',    'Loaded Weight': '295',  'Mag Cost': '500',   'Mag Weight': '60'}
        self.weapons_flamethrower_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Flamethrower',                      'Drop-Down Name': 'Flamethrower',                                      'Ammo Type': 'Normal',                      'Abbv': 'FT',                          'Effect': 'Area;Max 10',         'To-Hit': '6',      'Dam': '1D (4/3)',           'DP': '2',  'Cost': '500',    'Weight': '450',  'Space': '2',            'Shots': '10', 'Shot Cost': '25',    'Shot Weight': '5'     ,'Loaded Cost': '750',    'Loaded Weight': '500',  'Mag Cost': '300',   'Mag Weight': '65'}
        self.weapons_flamethrower_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Flamethrower',                      'Drop-Down Name': 'Flamethrower - High-Temp',                          'Ammo Type': 'High-Temp',                   'Abbv': 'FT w/Hi-Temp',                'Effect': 'Area;Max 10',         'To-Hit': '6',      'Dam': '1D+2 (5/1)',         'DP': '2',  'Cost': '500',    'Weight': '450',  'Space': '2',            'Shots': '10', 'Shot Cost': '100',   'Shot Weight': '7.5'   ,'Loaded Cost': '1500',   'Loaded Weight': '525',  'Mag Cost': '550',   'Mag Weight': '90'}
        self.weapons_flamethrower_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'HD Flamethrower',                   'Drop-Down Name': 'HD Flamethrower',                                   'Ammo Type': 'Normal',                      'Abbv': 'HDFT',                        'Effect': 'Area;Mac 15',         'To-Hit': '6',      'Dam': '2D (5/3)',           'DP': '3',  'Cost': '1250',   'Weight': '650',  'Space': '3',            'Shots': '10', 'Shot Cost': '50',    'Shot Weight': '10'    ,'Loaded Cost': '1750',   'Loaded Weight': '750',  'Mag Cost': '550',   'Mag Weight': '115'}
        self.weapons_flamethrower_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'HD Flamethrower',                   'Drop-Down Name': 'HD Flamethrower - High-Temp',                       'Ammo Type': 'High-Temp',                   'Abbv': 'HDFT w/Hi-Temp',              'Effect': 'Area;Mac 15',         'To-Hit': '6',      'Dam': '2D+4 (6/1)',         'DP': '3',  'Cost': '1250',   'Weight': '650',  'Space': '3',            'Shots': '10', 'Shot Cost': '200',   'Shot Weight': '15'    ,'Loaded Cost': '3250',   'Loaded Weight': '800',  'Mag Cost': '2050',  'Mag Weight': '165'}
        self.weapons_flamethrower_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Military Flamethrower',            'Drop-Down Name': '*Military Flamethrower',                            'Ammo Type': 'Normal',                      'Abbv': 'MFT',                         'Effect': 'Area;Mac 30',         'To-Hit': '6',      'Dam': '3D',                 'DP': '5',  'Cost': '2000',   'Weight': '1000', 'Space': '5',            'Shots': '10', 'Shot Cost': '100',   'Shot Weight': '15'    ,'Loaded Cost': '3000',   'Loaded Weight': '1150', 'Mag Cost': '1050',  'Mag Weight': '165'}
        self.weapons_flamethrower_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Military Flamethrower',            'Drop-Down Name': '*Military Flamethrower - High-Temp',                'Ammo Type': 'High-Temp',                   'Abbv': 'MFT w/Hi-Temp',               'Effect': 'Area;Mac 30',         'To-Hit': '6',      'Dam': '3D+6',               'DP': '5',  'Cost': '2000',   'Weight': '1000', 'Space': '5',            'Shots': '10', 'Shot Cost': '400',   'Shot Weight': '22.5'  ,'Loaded Cost': '6000',   'Loaded Weight': '1225', 'Mag Cost': '4050',  'Mag Weight': '240'}
        self.weapons_flamethrower_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '',                                  'Drop-Down Name': 'DROPPED GASSES',                                    'Ammo Type': '',                            'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '0',      'Weight': '0',     'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'SmokeScreen',                       'Drop-Down Name': 'SmokeScreen',                                       'Ammo Type': 'Normal',                      'Abbv': 'SS',                          'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '0',                  'DP': '4',  'Cost': '250',    'Weight': '25',   'Space': '1',            'Shots': '10', 'Shot Cost': '10',    'Shot Weight': '5'     ,'Loaded Cost': '350',    'Loaded Weight': '75',   'Mag Cost': '150',   'Mag Weight': '65'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'SmokeScreen',                       'Drop-Down Name': 'SmokeScreen - HotSmoke',                            'Ammo Type': 'HotSmoke',                    'Abbv': 'SSw/HotSmoke',                'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '0',                  'DP': '4',  'Cost': '250',    'Weight': '25',   'Space': '1',            'Shots': '10', 'Shot Cost': '15',    'Shot Weight': '5'     ,'Loaded Cost': '400',    'Loaded Weight': '75',   'Mag Cost': '200',   'Mag Weight': '65'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'SmokeScreen',                       'Drop-Down Name': 'SmokeScreen - Tear Gas',                            'Ammo Type': 'Tear Gas',                    'Abbv': 'SS w/Tear Gas',               'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '*',                  'DP': '4',  'Cost': '250',    'Weight': '25',   'Space': '1',            'Shots': '10', 'Shot Cost': '20',    'Shot Weight': '5'     ,'Loaded Cost': '450',    'Loaded Weight': '75',   'Mag Cost': '250',   'Mag Weight': '65'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Paint Spray',                       'Drop-Down Name': 'Paint Spray',                                       'Ammo Type': 'Normal',                      'Abbv': 'PS',                          'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '0',                  'DP': '2',  'Cost': '400',    'Weight': '25',   'Space': '1',            'Shots': '25', 'Shot Cost': '10',    'Shot Weight': '2'     ,'Loaded Cost': '650',    'Loaded Weight': '75',   'Mag Cost': '300',   'Mag Weight': '65'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Paint Spray',                       'Drop-Down Name': 'Paint Spray - StickyFoam Neutralizer',              'Ammo Type': 'StickyFoam Neutralizer',      'Abbv': 'PS, SF Neut.',                'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '0',                  'DP': '2',  'Cost': '400',    'Weight': '25',   'Space': '1',            'Shots': '25', 'Shot Cost': '50',    'Shot Weight': '2'     ,'Loaded Cost': '1650',   'Loaded Weight': '75',   'Mag Cost': '1250',  'Mag Weight': '65'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Gas Streamer',                      'Drop-Down Name': 'Gas Streamer - Smoke',                              'Ammo Type': 'Smoke',                       'Abbv': 'GS W/Smoke',                  'Effect': '1/2 inchx5',          'To-Hit': '0',      'Dam': '0',                  'DP': '1',  'Cost': '100',    'Weight': '50',   'Space': '1',            'Shots': '2',  'Shot Cost': '50',    'Shot Weight': '25'    ,'Loaded Cost': '200',    'Loaded Weight': '100',  'Mag Cost': '150',   'Mag Weight': '65'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Gas Streamer',                      'Drop-Down Name': 'Gas Streamer - Hot Smoke',                          'Ammo Type': 'Hot Smoke',                   'Abbv': 'GS W/Hot Smoke',              'Effect': '1/2 inchx5',          'To-Hit': '0',      'Dam': '0',                  'DP': '1',  'Cost': '100',    'Weight': '50',   'Space': '1',            'Shots': '2',  'Shot Cost': '75',    'Shot Weight': '25'    ,'Loaded Cost': '250',    'Loaded Weight': '100',  'Mag Cost': '200',   'Mag Weight': '65'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Gas Streamer',                      'Drop-Down Name': 'Gas Streamer - Paint',                              'Ammo Type': 'Paint',                       'Abbv': 'GS w/Paint',                  'Effect': '1/2 inchx5',          'To-Hit': '0',      'Dam': '0',                  'DP': '1',  'Cost': '100',    'Weight': '50',   'Space': '1',            'Shots': '2',  'Shot Cost': '50',    'Shot Weight': '10'    ,'Loaded Cost': '200',    'Loaded Weight': '70',   'Mag Cost': '150',   'Mag Weight': '35'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Gas Streamer',                      'Drop-Down Name': 'Gas Streamer - StickyFoam Neutralizer',             'Ammo Type': 'StickyFoam Neutralizer',      'Abbv': 'GS w/SF Neut.',               'Effect': '1/2 inchx5',          'To-Hit': '0',      'Dam': '0',                  'DP': '1',  'Cost': '100',    'Weight': '50',   'Space': '1',            'Shots': '2',  'Shot Cost': '250',   'Shot Weight': '10'    ,'Loaded Cost': '600',    'Loaded Weight': '70',   'Mag Cost': '650',   'Mag Weight': '35'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Gas Streamer',                      'Drop-Down Name': 'Gas Streamer - Tear Gas',                           'Ammo Type': 'Tear Gas',                    'Abbv': 'GS w/Tear Gas',               'Effect': '1/2 inchx5',          'To-Hit': '0',      'Dam': '*',                  'DP': '1',  'Cost': '100',    'Weight': '50',   'Space': '1',            'Shots': '2',  'Shot Cost': '100',   'Shot Weight': '25'    ,'Loaded Cost': '300',    'Loaded Weight': '100',  'Mag Cost': '250',   'Mag Weight': '65'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Gas Streamer',                     'Drop-Down Name': '*Gas Streamer - Toxin Gas',                         'Ammo Type': 'Toxin Gas',                   'Abbv': 'GS w/Toxin Gas',              'Effect': '1/2 inchx5',          'To-Hit': '0',      'Dam': '*',                  'DP': '1',  'Cost': '100',    'Weight': '50',   'Space': '1',            'Shots': '2',  'Shot Cost': '10000', 'Shot Weight': '25'    ,'Loaded Cost': '20100',  'Loaded Weight': '100',  'Mag Cost': '20050', 'Mag Weight': '65'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Flame Cloud Ejector',               'Drop-Down Name': 'Flame Cloud Ejector',                               'Ammo Type': 'Normal',                      'Abbv': 'FCE',                         'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '1D-1 (3/1)',         'DP': '1',  'Cost': '500',    'Weight': '50',   'Space': '2',            'Shots': '10', 'Shot Cost': '60',    'Shot Weight': '5'     ,'Loaded Cost': '1100',   'Loaded Weight': '100',  'Mag Cost': '650',   'Mag Weight': '65'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Flame Cloud Streamer',              'Drop-Down Name': 'Flame Cloud Streamer',                              'Ammo Type': 'Normal',                      'Abbv': 'FCGS',                        'Effect': '1/2 inchx5',          'To-Hit': '0',      'Dam': '1D-1 (3/1)',         'DP': '1',  'Cost': '200',    'Weight': '100',  'Space': '2',            'Shots': '2',  'Shot Cost': '300',   'Shot Weight': '25'    ,'Loaded Cost': '800',    'Loaded Weight': '150',  'Mag Cost': '650',   'Mag Weight': '65'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Cloud Bomb',                        'Drop-Down Name': 'Cloud Bomb',                                        'Ammo Type': 'Normal',                      'Abbv': 'CBSS',                        'Effect': '2 inch Radius',       'To-Hit': '6',      'Dam': '*',                  'DP': '1',  'Cost': '1000',   'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '1000',   'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Toxin Gas',                        'Drop-Down Name': '*Toxin Gas',                                        'Ammo Type': 'Normal',                      'Abbv': 'TXG',                         'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '*',                  'DP': '3',  'Cost': '500',    'Weight': '25',   'Space': '1',            'Shots': '10', 'Shot Cost': '2000',  'Shot Weight': '5'     ,'Loaded Cost': '20500',  'Loaded Weight': '75',   'Mag Cost': '20050', 'Mag Weight': '65'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Toxic Gas',                        'Drop-Down Name': '*Toxic Gas - Super Acid',                           'Ammo Type': 'Super Acid',                  'Abbv': 'TXG',                         'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '*',                  'DP': '3',  'Cost': '500',    'Weight': '25',   'Space': '1',            'Shots': '10', 'Shot Cost': '2000',  'Shot Weight': '5'     ,'Loaded Cost': '20500',  'Loaded Weight': '75',   'Mag Cost': '20500', 'Mag Weight': '65'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'HD Smokescreen',                    'Drop-Down Name': 'HD Smokescreen',                                    'Ammo Type': 'Normal',                      'Abbv': 'HDSS',                        'Effect': '1x2',                 'To-Hit': '0',      'Dam': '0',                  'DP': '4',  'Cost': '500',    'Weight': '50',   'Space': '2',            'Shots': '10', 'Shot Cost': '40',    'Shot Weight': '20'    ,'Loaded Cost': '900',    'Loaded Weight': '250',  'Mag Cost': '450',   'Mag Weight': '215'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'HD Smokescreen',                    'Drop-Down Name': 'HD Smokescreen - Hot Smoke',                        'Ammo Type': 'Hot Smoke',                   'Abbv': 'HDSS w/ Hot',                 'Effect': '1x2',                 'To-Hit': '0',      'Dam': '0',                  'DP': '4',  'Cost': '500',    'Weight': '50',   'Space': '2',            'Shots': '10', 'Shot Cost': '60',    'Shot Weight': '20'    ,'Loaded Cost': '1100',   'Loaded Weight': '250',  'Mag Cost': '650',   'Mag Weight': '215'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'HD Smokescreen',                    'Drop-Down Name': 'HD Smokescreen - Tear Gas',                         'Ammo Type': 'Tear Gas',                    'Abbv': 'HDSS w/Tear Gas',             'Effect': '1x2',                 'To-Hit': '0',      'Dam': '*',                  'DP': '4',  'Cost': '500',    'Weight': '50',   'Space': '2',            'Shots': '10', 'Shot Cost': '80',    'Shot Weight': '20'    ,'Loaded Cost': '1300',   'Loaded Weight': '250',  'Mag Cost': '850',   'Mag Weight': '215'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'HD Paint Spray',                    'Drop-Down Name': 'HD Paint Spray',                                    'Ammo Type': 'Normal',                      'Abbv': 'HDPS',                        'Effect': '1x2',                 'To-Hit': '0',      'Dam': '0',                  'DP': '3',  'Cost': '800',    'Weight': '50',   'Space': '2',            'Shots': '10', 'Shot Cost': '40',    'Shot Weight': '8'     ,'Loaded Cost': '1200',   'Loaded Weight': '130',  'Mag Cost': '450',   'Mag Weight': '95'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'HD Paint Spray',                    'Drop-Down Name': 'HD Paint Spray - StickyFoam Neutralizer',           'Ammo Type': 'StickyFoam Neutralizer',      'Abbv': 'HDPS w/SF Neut',              'Effect': '1x2',                 'To-Hit': '0',      'Dam': '0',                  'DP': '3',  'Cost': '800',    'Weight': '50',   'Space': '2',            'Shots': '10', 'Shot Cost': '200',   'Shot Weight': '8'     ,'Loaded Cost': '2800',   'Loaded Weight': '130',  'Mag Cost': '2050',  'Mag Weight': '95'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'HD Flame Cloud Ejector',            'Drop-Down Name': 'HD Flame Cloud Ejector',                            'Ammo Type': 'Normal',                      'Abbv': 'HDFCE',                       'Effect': '1x2',                 'To-Hit': '0',      'Dam': '1D-1 (3/1)',         'DP': '2',  'Cost': '1000',   'Weight': '100',  'Space': '3',            'Shots': '10', 'Shot Cost': '240',   'Shot Weight': '20'    ,'Loaded Cost': '3400',   'Loaded Weight': '300',  'Mag Cost': '2450',  'Mag Weight': '215'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*HD Toxin Gas Ejector',             'Drop-Down Name': '*HD Toxin Gas Ejector',                             'Ammo Type': 'Normal',                      'Abbv': 'HDTXG',                       'Effect': '1x2',                 'To-Hit': '0',      'Dam': '*',                  'DP': '3',  'Cost': '1000',   'Weight': '50',   'Space': '2',            'Shots': '10', 'Shot Cost': '8000',  'Shot Weight': '20'    ,'Loaded Cost': '81000',  'Loaded Weight': '250',  'Mag Cost': '80050', 'Mag Weight': '215'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*HD Toxin Gas Ejector',             'Drop-Down Name': '*HD Toxin Gas Ejector - Super Acid',                'Ammo Type': 'Super Acid',                  'Abbv': 'HDTXG',                       'Effect': '1x2',                 'To-Hit': '0',      'Dam': '*',                  'DP': '3',  'Cost': '1000',   'Weight': '50',   'Space': '2',            'Shots': '10', 'Shot Cost': '8000',  'Shot Weight': '20'    ,'Loaded Cost': '81000',  'Loaded Weight': '250',  'Mag Cost': '80050', 'Mag Weight': '215'}
        self.weapons_dropped_gas_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '',                                  'Drop-Down Name': 'DROPPED LIQUIDS',                                   'Ammo Type': '',                            'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '0',      'Weight': '0',     'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_dropped_liquid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'StickyFoam Sprayer',                'Drop-Down Name': 'StickyFoam Sprayer',                                'Ammo Type': 'Normal',                      'Abbv': 'SfS',                         'Effect': '1x1/2 inch',          'To-Hit': '0',      'Dam': '*',                  'DP': '3',  'Cost': '750',    'Weight': '25',   'Space': '2',            'Shots': '25', 'Shot Cost': '30',    'Shot Weight': '2'     ,'Loaded Cost': '1500',   'Loaded Weight': '75',   'Mag Cost': '350',   'Mag Weight': '65'}
        self.weapons_dropped_liquid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Oil Jet',                           'Drop-Down Name': 'Oil Jet',                                           'Ammo Type': 'Normal',                      'Abbv': 'OJ',                          'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '0',                  'DP': '3',  'Cost': '250',    'Weight': '25',   'Space': '2',            'Shots': '25', 'Shot Cost': '10',    'Shot Weight': '2'     ,'Loaded Cost': '500',    'Loaded Weight': '75',   'Mag Cost': '300',   'Mag Weight': '65'}
        self.weapons_dropped_liquid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Oil Jet',                           'Drop-Down Name': 'Oil Jet - Pyrophoric',                              'Ammo Type': 'Pyrophoric',                  'Abbv': 'POJ',                         'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '1D-2 (3/2)',         'DP': '3',  'Cost': '250',    'Weight': '25',   'Space': '2',            'Shots': '25', 'Shot Cost': '50',    'Shot Weight': '2'     ,'Loaded Cost': '1500',   'Loaded Weight': '75',   'Mag Cost': '1300',  'Mag Weight': '65'}
        self.weapons_dropped_liquid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'HD Oil Jet',                        'Drop-Down Name': 'HD Oil Jet',                                        'Ammo Type': 'Normal',                      'Abbv': 'HDOJ',                        'Effect': '1x2',                 'To-Hit': '0',      'Dam': '0',                  'DP': '4',  'Cost': '500',    'Weight': '50',   'Space': '3',            'Shots': '10', 'Shot Cost': '40',    'Shot Weight': '8'     ,'Loaded Cost': '900',    'Loaded Weight': '130',  'Mag Cost': '450',   'Mag Weight': '95'}
        self.weapons_dropped_liquid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'HD Oil Jet',                        'Drop-Down Name': 'HD Oil Jet - Pyrophoric',                           'Ammo Type': 'Pyrophoric',                  'Abbv': 'HDPOJ',                       'Effect': '1x2',                 'To-Hit': '0',      'Dam': '1D-2 (3/2)',         'DP': '4',  'Cost': '500',    'Weight': '50',   'Space': '3',            'Shots': '10', 'Shot Cost': '200',   'Shot Weight': '8'     ,'Loaded Cost': '2500',   'Loaded Weight': '130',  'Mag Cost': '2050',  'Mag Weight': '95'}
        self.weapons_dropped_liquid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Flaming Oil Jet',                   'Drop-Down Name': 'Flaming Oil Jet',                                   'Ammo Type': 'Normal',                      'Abbv': 'FOJ',                         'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '1D-2 (3/2)',         'DP': '3',  'Cost': '300',    'Weight': '30',   'Space': '2',            'Shots': '25', 'Shot Cost': '35',    'Shot Weight': '2'     ,'Loaded Cost': '1175',   'Loaded Weight': '80',   'Mag Cost': '925',   'Mag Weight': '65'}
        self.weapons_dropped_liquid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Flaming Oil Jet',                   'Drop-Down Name': 'Flaming Oil Jet - High-Temp Fuel',                  'Ammo Type': 'High-Temp Fuel',              'Abbv': 'FOJ-HT',                      'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '1d (4/1)',           'DP': '3',  'Cost': '300',    'Weight': '30',   'Space': '2',            'Shots': '25', 'Shot Cost': '140',   'Shot Weight': '3'     ,'Loaded Cost': '3800',   'Loaded Weight': '105',  'Mag Cost': '3550',  'Mag Weight': '90'}
        self.weapons_dropped_liquid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'HD Flaming Oil Jet',                'Drop-Down Name': 'HD Flaming Oil Jet',                                'Ammo Type': 'Normal',                      'Abbv': 'HDFOJ',                       'Effect': '1x2',                 'To-Hit': '0',      'Dam': '1D-2 (3/2)',         'DP': '4',  'Cost': '550',    'Weight': '60',   'Space': '3',            'Shots': '10', 'Shot Cost': '140',   'Shot Weight': '8'     ,'Loaded Cost': '1950',   'Loaded Weight': '140',  'Mag Cost': '1450',  'Mag Weight': '95'}
        self.weapons_dropped_liquid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'HD Flaming Oil Jet',                'Drop-Down Name': 'HD Flaming Oil Jet - High-Temp Fuel',               'Ammo Type': 'High-Temp Fuel',              'Abbv': 'HDFOJ-HT',                    'Effect': '1x2',                 'To-Hit': '0',      'Dam': '1D (4/1)',           'DP': '4',  'Cost': '550',    'Weight': '60',   'Space': '3',            'Shots': '10', 'Shot Cost': '560',   'Shot Weight': '12'    ,'Loaded Cost': '6150',   'Loaded Weight': '180',  'Mag Cost': '5650',  'Mag Weight': '135'}
        self.weapons_dropped_liquid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Ice Dropper',                       'Drop-Down Name': 'Ice Dropper',                                       'Ammo Type': 'Normal',                      'Abbv': 'ID',                          'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '0',                  'DP': '3',  'Cost': '750',    'Weight': '50',   'Space': '2',            'Shots': '25', 'Shot Cost': '20',    'Shot Weight': '2'     ,'Loaded Cost': '1250',   'Loaded Weight': '100',  'Mag Cost': '550',   'Mag Weight': '65'}
        self.weapons_dropped_liquid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Heavy Duty Ice Dropper',            'Drop-Down Name': 'Heavy Duty Ice Dropper',                            'Ammo Type': 'Normal',                      'Abbv': 'HDID',                        'Effect': '1x2',                 'To-Hit': '0',      'Dam': '0',                  'DP': '4',  'Cost': '1000',   'Weight': '100',  'Space': '3',            'Shots': '10', 'Shot Cost': '100',   'Shot Weight': '10'    ,'Loaded Cost': '2000',   'Loaded Weight': '200',  'Mag Cost': '1050',  'Mag Weight': '115'}
        self.weapons_dropped_liquid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '',                                  'Drop-Down Name': 'DROPPED SOLIDS',                                    'Ammo Type': '',                            'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '0',      'Weight': '0',     'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Chaff Dispenser',                   'Drop-Down Name': 'Chaff Dispenser',                                   'Ammo Type': 'Normal',                      'Abbv': 'CD',                          'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '0',                  'DP': '2',  'Cost': '300',    'Weight': '25',   'Space': '1',            'Shots': '10', 'Shot Cost': '10',    'Shot Weight': '2'     ,'Loaded Cost': '400',    'Loaded Weight': '45',   'Mag Cost': '150',   'Mag Weight': '35'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'HD Chaff Dispenser',                'Drop-Down Name': 'HD Chaff Dispenser',                                'Ammo Type': 'Normal',                      'Abbv': 'HDCD',                        'Effect': '1x2',                 'To-Hit': '0',      'Dam': '0',                  'DP': '2',  'Cost': '600',    'Weight': '50',   'Space': '2',            'Shots': '10', 'Shot Cost': '40',    'Shot Weight': '8'     ,'Loaded Cost': '1000',   'Loaded Weight': '130',  'Mag Cost': '450',   'Mag Weight': '95'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Depth Charge',                      'Drop-Down Name': 'Depth Charge',                                      'Ammo Type': 'Normal',                      'Abbv': 'DC',                          'Effect': '*',                   'To-Hit': '0',      'Dam': '1D+3*',              'DP': '5',  'Cost': '250',    'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '250',    'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Large Depth Charge',                'Drop-Down Name': 'Large Depth Charge',                                'Ammo Type': 'Normal',                      'Abbv': 'LDC',                         'Effect': '*',                   'To-Hit': '0',      'Dam': '10D*',               'DP': '8',  'Cost': '500',    'Weight': '250',  'Space': '2',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '500',    'Loaded Weight': '250',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Spike Dropper',                     'Drop-Down Name': 'Spike Dropper',                                     'Ammo Type': 'Normal',                      'Abbv': 'SD',                          'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '1D',                 'DP': '4',  'Cost': '100',    'Weight': '25',   'Space': '1',            'Shots': '10', 'Shot Cost': '20',    'Shot Weight': '5'     ,'Loaded Cost': '300',    'Loaded Weight': '75',   'Mag Cost': '250',   'Mag Weight': '65'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Spike Dropper',                     'Drop-Down Name': 'Spike Dropper - Catalytic Spikes',                  'Ammo Type': 'Catalytic Spikes',            'Abbv': 'SD',                          'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '1d*',                'DP': '4',  'Cost': '100',    'Weight': '25',   'Space': '1',            'Shots': '10', 'Shot Cost': '60',    'Shot Weight': '5'     ,'Loaded Cost': '700',    'Loaded Weight': '75',   'Mag Cost': '650',   'Mag Weight': '65'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Spike Dropper',                     'Drop-Down Name': 'Spike Dropper - Crystal Spikes',                    'Ammo Type': 'Crystal Spikes',              'Abbv': 'SD',                          'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '1D',                 'DP': '4',  'Cost': '100',    'Weight': '25',   'Space': '1',            'Shots': '10', 'Shot Cost': '30',    'Shot Weight': '4'     ,'Loaded Cost': '400',    'Loaded Weight': '65',   'Mag Cost': '350',   'Mag Weight': '45'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Spike Dropper',                     'Drop-Down Name': 'Spike Dropper - Explosive Spikes',                  'Ammo Type': 'Explosive Spikes',            'Abbv': 'SD,EXP',                      'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '1d+1(1d-1)',         'DP': '4',  'Cost': '100',    'Weight': '25',   'Space': '1',            'Shots': '10', 'Shot Cost': '50',    'Shot Weight': '5'     ,'Loaded Cost': '600',    'Loaded Weight': '75',   'Mag Cost': '550',   'Mag Weight': '65'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Spike Dropper',                     'Drop-Down Name': 'Spike Dropper - Incendiary Spikes',                 'Ammo Type': 'Incendiary Spikes',           'Abbv': 'SD,INC',                      'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '1d-1* (2/2)',        'DP': '4',  'Cost': '100',    'Weight': '25',   'Space': '1',            'Shots': '10', 'Shot Cost': '50',    'Shot Weight': '5'     ,'Loaded Cost': '600',    'Loaded Weight': '75',   'Mag Cost': '550',   'Mag Weight': '65'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Drop-Spike Plate',                  'Drop-Down Name': 'Drop-Spike Plate',                                  'Ammo Type': 'Normal',                      'Abbv': 'DSP',                         'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '2d(1d)',             'DP': '4',  'Cost': '200',    'Weight': '50',   'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '200',    'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Drop-Spike Plate',                  'Drop-Down Name': 'Drop-Spike Plate - Radio',                          'Ammo Type': 'Radio',                       'Abbv': 'RDSP',                        'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '2d(1d)',             'DP': '4',  'Cost': '400',    'Weight': '50',   'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '200',    'Loaded Weight': '50',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Large Drop-Spike Plate',            'Drop-Down Name': 'Large Drop-Spike Plate',                            'Ammo Type': 'Normal',                      'Abbv': 'LDSP',                        'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '2d(1d)',             'DP': '6',  'Cost': '350',    'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '350',    'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Large Drop-Spike Plate',            'Drop-Down Name': 'Large Drop-Spike Plate - Radio',                    'Ammo Type': 'Radio',                       'Abbv': 'RLDSP',                       'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '2d(1d)',             'DP': '6',  'Cost': '700',    'Weight': '100',  'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '350',    'Loaded Weight': '100',  'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Fake Drop Spike Plate',             'Drop-Down Name': 'Fake Drop Spike Plate',                             'Ammo Type': 'Normal',                      'Abbv': 'FDSP',                        'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '0',                  'DP': '1',  'Cost': '50',     'Weight': '10',   'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '50',     'Loaded Weight': '10',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Fake Drop Spike Plate',             'Drop-Down Name': 'Fake Drop Spike Plate - Large',                     'Ammo Type': 'Large',                       'Abbv': 'FLDSP',                       'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '0',                  'DP': '1',  'Cost': '75',     'Weight': '10',   'Space': '1',            'Shots': '1',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '75',     'Loaded Weight': '10',   'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Junk Dropper',                      'Drop-Down Name': 'Junk Dropper',                                      'Ammo Type': 'Normal',                      'Abbv': 'JD',                          'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '1d-3',               'DP': '4',  'Cost': '50',     'Weight': '25',   'Space': '1',            'Shots': '10', 'Shot Cost': '0',     'Shot Weight': '10'    ,'Loaded Cost': '50',     'Loaded Weight': '125',  'Mag Cost': '50',    'Mag Weight': '115'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Junk Dropper',                      'Drop-Down Name': 'Junk Dropper - Sand Ammo',                          'Ammo Type': 'Sand Ammo',                   'Abbv': 'JD-S',                        'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '',                   'DP': '4',  'Cost': '50',     'Weight': '25',   'Space': '1',            'Shots': '10', 'Shot Cost': '0',     'Shot Weight': '10'    ,'Loaded Cost': '50',     'Loaded Weight': '125',  'Mag Cost': '50',    'Mag Weight': '115'}
        self.weapons_dropped_solid_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '',                                  'Drop-Down Name': 'MINEDROPPERS',                                      'Ammo Type': '',                            'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '0',      'Weight': '0',     'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Minedropper',                       'Drop-Down Name': 'Minedropper',                                       'Ammo Type': 'Normal',                      'Abbv': 'MD',                          'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '1d/2d',              'DP': '2',  'Cost': '500',    'Weight': '150',  'Space': '2',            'Shots': '10', 'Shot Cost': '50',    'Shot Weight': '5'     ,'Loaded Cost': '1000',   'Loaded Weight': '200',  'Mag Cost': '550',   'Mag Weight': '65'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Minedropper',                       'Drop-Down Name': 'Minedropper - Anti-Ped',                            'Ammo Type': 'Anti-Ped',                    'Abbv': 'MD, Anti-Ped',                'Effect': '1 inch Radius',       'To-Hit': '0',      'Dam': '2d/1d/0',            'DP': '2',  'Cost': '500',    'Weight': '150',  'Space': '2',            'Shots': '10', 'Shot Cost': '25',    'Shot Weight': '3'     ,'Loaded Cost': '750',    'Loaded Weight': '180',  'Mag Cost': '300',   'Mag Weight': '45'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Minedropper',                       'Drop-Down Name': 'Minedropper - Beacon',                              'Ammo Type': 'Beacon',                      'Abbv': 'MD, Beacon',                  'Effect': '1 x 1',               'To-Hit': '0',      'Dam': '0',                  'DP': '2',  'Cost': '500',    'Weight': '150',  'Space': '2',            'Shots': '10', 'Shot Cost': '200',   'Shot Weight': '5'     ,'Loaded Cost': '2500',   'Loaded Weight': '200',  'Mag Cost': '2050',  'Mag Weight': '65'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Minedropper',                       'Drop-Down Name': 'Minedropper - Smoke',                               'Ammo Type': 'Smoke',                       'Abbv': 'MD, Smoke',                   'Effect': '1 x 1',               'To-Hit': '0',      'Dam': '0',                  'DP': '2',  'Cost': '500',    'Weight': '150',  'Space': '2',            'Shots': '10', 'Shot Cost': '45',    'Shot Weight': '5'     ,'Loaded Cost': '950',    'Loaded Weight': '200',  'Mag Cost': '500',   'Mag Weight': '65'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Minedropper',                       'Drop-Down Name': 'Minedropper - Hot Smoke',                           'Ammo Type': 'Hot Smoke',                   'Abbv': 'MD, Hot Smoke',               'Effect': '1 x 1',               'To-Hit': '0',      'Dam': '0',                  'DP': '2',  'Cost': '500',    'Weight': '150',  'Space': '2',            'Shots': '10', 'Shot Cost': '55',    'Shot Weight': '5'     ,'Loaded Cost': '1050',   'Loaded Weight': '200',  'Mag Cost': '600',   'Mag Weight': '65'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Minedropper',                       'Drop-Down Name': 'Minedropper - Paint',                               'Ammo Type': 'Paint',                       'Abbv': 'MD, Paint',                   'Effect': '1 x 1',               'To-Hit': '0',      'Dam': '0',                  'DP': '2',  'Cost': '500',    'Weight': '150',  'Space': '2',            'Shots': '10', 'Shot Cost': '45',    'Shot Weight': '5'     ,'Loaded Cost': '950',    'Loaded Weight': '200',  'Mag Cost': '500',   'Mag Weight': '65'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Minedropper',                       'Drop-Down Name': 'Minedropper - Paint, Glow-in-the-dark',             'Ammo Type': 'Paint, Glow-in-the-dark',     'Abbv': 'MD, Paint, Glow-in-the-dark', 'Effect': '1 x 1',               'To-Hit': '0',      'Dam': '0',                  'DP': '2',  'Cost': '500',    'Weight': '150',  'Space': '2',            'Shots': '10', 'Shot Cost': '105',   'Shot Weight': '5'     ,'Loaded Cost': '1550',   'Loaded Weight': '200',  'Mag Cost': '1100',  'Mag Weight': '65'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Minedropper',                       'Drop-Down Name': 'Minedropper - Flame Cloud',                         'Ammo Type': 'Flame Cloud',                 'Abbv': 'MD, Flame Cloud',             'Effect': '1 x 1',               'To-Hit': '0',      'Dam': '1d-1 (3/1)',         'DP': '2',  'Cost': '500',    'Weight': '150',  'Space': '2',            'Shots': '10', 'Shot Cost': '145',   'Shot Weight': '5'     ,'Loaded Cost': '1950',   'Loaded Weight': '200',  'Mag Cost': '1500',  'Mag Weight': '65'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Minedropper',                       'Drop-Down Name': 'Minedropper - StickyFoam Neutralizer',              'Ammo Type': 'StickyFoam Neutralizer',      'Abbv': 'MD, SF Neut.',                'Effect': '1 x 1',               'To-Hit': '0',      'Dam': '*',                  'DP': '2',  'Cost': '500',    'Weight': '150',  'Space': '2',            'Shots': '10', 'Shot Cost': '250',   'Shot Weight': '5'     ,'Loaded Cost': '3000',   'Loaded Weight': '200',  'Mag Cost': '2550',  'Mag Weight': '65'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Minedropper',                       'Drop-Down Name': 'Minedropper - Tear Gas',                            'Ammo Type': 'Tear Gas',                    'Abbv': 'MD, Tear Gas',                'Effect': '1 x 1',               'To-Hit': '0',      'Dam': '0',                  'DP': '2',  'Cost': '500',    'Weight': '150',  'Space': '2',            'Shots': '10', 'Shot Cost': '65',    'Shot Weight': '5'     ,'Loaded Cost': '1150',   'Loaded Weight': '200',  'Mag Cost': '700',   'Mag Weight': '65'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Minedropper',                      'Drop-Down Name': '*Minedropper - Toxin Gas',                          'Ammo Type': 'Toxin Gas',                   'Abbv': 'MD, Toxin Gas',               'Effect': '1 x 1',               'To-Hit': '0',      'Dam': '0',                  'DP': '2',  'Cost': '500',    'Weight': '150',  'Space': '2',            'Shots': '10', 'Shot Cost': '4025',  'Shot Weight': '5'     ,'Loaded Cost': '40750',  'Loaded Weight': '200',  'Mag Cost': '40300', 'Mag Weight': '65'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Minedropper',                       'Drop-Down Name': 'Minedropper - Fake Mines',                          'Ammo Type': 'Fake Mines',                  'Abbv': 'MD, Fake Mines',              'Effect': '0',                   'To-Hit': '0',      'Dam': '0',                  'DP': '2',  'Cost': '500',    'Weight': '150',  'Space': '2',            'Shots': '10', 'Shot Cost': '10',    'Shot Weight': '5'     ,'Loaded Cost': '600',    'Loaded Weight': '200',  'Mag Cost': '150',   'Mag Weight': '65'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Minedropper',                       'Drop-Down Name': 'Minedropper - Floating',                            'Ammo Type': 'Floating',                    'Abbv': 'MD, Floating',                'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '1d*',                'DP': '2',  'Cost': '500',    'Weight': '150',  'Space': '2',            'Shots': '10', 'Shot Cost': '120',   'Shot Weight': '5'     ,'Loaded Cost': '1700',   'Loaded Weight': '200',  'Mag Cost': '1750',  'Mag Weight': '215'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Minedropper',                       'Drop-Down Name': 'Minedropper - Napalm',                              'Ammo Type': 'Napalm',                      'Abbv': 'MD, Napalm',                  'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '1d* (4/3)',          'DP': '2',  'Cost': '500',    'Weight': '150',  'Space': '2',            'Shots': '10', 'Shot Cost': '60',    'Shot Weight': '5'     ,'Loaded Cost': '1100',   'Loaded Weight': '200',  'Mag Cost': '1150',  'Mag Weight': '215'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Spear 1000 MD',                     'Drop-Down Name': 'Spear 1000 MD',                                     'Ammo Type': 'Normal',                      'Abbv': 'SMD',                         'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '1d-3/2d+3',          'DP': '2',  'Cost': '750',    'Weight': '150',  'Space': '2',            'Shots': '5',  'Shot Cost': '100',   'Shot Weight': '10'    ,'Loaded Cost': '1250',   'Loaded Weight': '200',  'Mag Cost': '550',   'Mag Weight': '65'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Spear 1000 MD',                     'Drop-Down Name': 'Spear 1000 MD - TDX',                               'Ammo Type': 'TDX',                         'Abbv': 'SMD, TDX',                    'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '1d+3/1d-2',          'DP': '2',  'Cost': '750',    'Weight': '150',  'Space': '2',            'Shots': '5',  'Shot Cost': '100',   'Shot Weight': '10'    ,'Loaded Cost': '1250',   'Loaded Weight': '200',  'Mag Cost': '550',   'Mag Weight': '65'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Spear 1000 MD',                     'Drop-Down Name': 'Spear 1000 MD - Napalm',                            'Ammo Type': 'Napalm',                      'Abbv': 'SMD, Napalm',                 'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '1d/2d*',             'DP': '2',  'Cost': '750',    'Weight': '150',  'Space': '2',            'Shots': '5',  'Shot Cost': '150',   'Shot Weight': '10'    ,'Loaded Cost': '1500',   'Loaded Weight': '200',  'Mag Cost': '800',   'Mag Weight': '65'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Spear 1000 MD',                     'Drop-Down Name': 'Spear 1000 MD - Spider Mine',                       'Ammo Type': 'Spider Mine',                 'Abbv': 'SMD,Spider',                  'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '1d/2d',              'DP': '2',  'Cost': '750',    'Weight': '150',  'Space': '2',            'Shots': '5',  'Shot Cost': '150',   'Shot Weight': '10'    ,'Loaded Cost': '1500',   'Loaded Weight': '200',  'Mag Cost': '800',   'Mag Weight': '65'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Heavy Mine Dropper',               'Drop-Down Name': '*Heavy Mine Dropper',                               'Ammo Type': 'Normal',                      'Abbv': 'HMD',                         'Effect': '1',                   'To-Hit': '0',      'Dam': '3D/2D',              'DP': '3',  'Cost': '1500',   'Weight': '250',  'Space': '4',            'Shots': '10', 'Shot Cost': '200',   'Shot Weight': '20'    ,'Loaded Cost': '3500',   'Loaded Weight': '450',  'Mag Cost': '2050',  'Mag Weight': '215'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '*Heavy Mine Dropper',               'Drop-Down Name': '*Heavy Mine Dropper - Spider Mine',                 'Ammo Type': 'Spider Mine',                 'Abbv': 'HMD, Spider',                 'Effect': '1',                   'To-Hit': '0',      'Dam': '2d+1/1d+1',          'DP': '3',  'Cost': '1500',   'Weight': '250',  'Space': '4',            'Shots': '10', 'Shot Cost': '300',   'Shot Weight': '20'    ,'Loaded Cost': '4500',   'Loaded Weight': '450',  'Mag Cost': '3050',  'Mag Weight': '215'}
        self.weapons_minedroppers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': '',                                  'Drop-Down Name': 'DISCHARGERS',                                       'Ammo Type': '',                            'Abbv': '',                            'Effect': '',                    'To-Hit': '',       'Dam': '',                   'DP': '',   'Cost': '0',      'Weight': '0',     'Space': '0',             'Shots': '',   'Shot Cost': '',      'Shot Weight': ''      ,'Loaded Cost': '',       'Loaded Weight': '',     'Mag Cost': '',      'Mag Weight': ''}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Chaff Discharger',                  'Drop-Down Name': 'Chaff Discharger',                                  'Ammo Type': 'Normal',                      'Abbv': 'ChD',                         'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '0',                  'DP': '0',  'Cost': '50',     'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Fake Discharger',                   'Drop-Down Name': 'Fake Discharger',                                   'Ammo Type': 'Normal',                      'Abbv': 'FkD',                         'Effect': '0',                   'To-Hit': '0',      'Dam': '0',                  'DP': '0',  'Cost': '5',      'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Flame Cloud Discharger',            'Drop-Down Name': 'Flame Cloud Discharger',                            'Ammo Type': 'Normal',                      'Abbv': 'FCD',                         'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '1d-1 (3/1)',         'DP': '0',  'Cost': '150',    'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Flaming Oil Discharger',            'Drop-Down Name': 'Flaming Oil Discharger',                            'Ammo Type': 'Normal',                      'Abbv': 'FOD',                         'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '1d-2 (3/2)',         'DP': '0',  'Cost': '100',    'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Flechette Discharger',              'Drop-Down Name': 'Flechette Discharger',                              'Ammo Type': 'Normal',                      'Abbv': 'FD',                          'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '0 (1d)',             'DP': '0',  'Cost': '50',     'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Foam Discharger',                   'Drop-Down Name': 'Foam Discharger',                                   'Ammo Type': 'Normal',                      'Abbv': 'FmD',                         'Effect': '1/2 inchx1/2 inch',   'To-Hit': '0',      'Dam': '*',                  'DP': '0',  'Cost': '25',     'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Hot Smoke Discharger',              'Drop-Down Name': 'Hot Smoke Discharger',                              'Ammo Type': 'Normal',                      'Abbv': 'HsD',                         'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '0',                  'DP': '0',  'Cost': '65',     'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Ice Discharger',                    'Drop-Down Name': 'Ice Discharger',                                    'Ammo Type': 'Normal',                      'Abbv': 'IcD',                         'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '',                   'DP': '0',  'Cost': '75',     'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Oil Dscharger',                     'Drop-Down Name': 'Oil Dscharger',                                     'Ammo Type': 'Normal',                      'Abbv': 'OD',                          'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '',                   'DP': '0',  'Cost': '50',     'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Paint Discharger',                  'Drop-Down Name': 'Paint Discharger',                                  'Ammo Type': 'Normal',                      'Abbv': 'PD',                          'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '',                   'DP': '0',  'Cost': '40',     'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Paint Discharger',                  'Drop-Down Name': 'Paint Discharger - Glow-in-the-dark',               'Ammo Type': 'Glow-in-the-dark',            'Abbv': 'PD/glow',                     'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '',                   'DP': '0',  'Cost': '160',    'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Point-Defense Discharger',          'Drop-Down Name': 'Point-Defense Discharger',                 'Ammo Type': 'Normal',                      'Abbv': 'PDG',                         'Effect': '1 inch Radius',       'To-Hit': '0',      'Dam': '1/2 inch (1d)',      'DP': '0',  'Cost': '100',    'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Pyrophoric Oil Discharger',         'Drop-Down Name': 'Pyrophoric Oil Discharger',                'Ammo Type': 'Normal',                      'Abbv': 'POD',                         'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '1D-2 (3/2)',         'DP': '0',  'Cost': '250',    'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Sand Discharger',                   'Drop-Down Name': 'Sand Discharger',                                   'Ammo Type': 'Normal',                      'Abbv': 'SaD',                         'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '0',                  'DP': '0',  'Cost': '25',     'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Smoke Discharger',                  'Drop-Down Name': 'Smoke Discharger',                                  'Ammo Type': 'Normal',                      'Abbv': 'SkD',                         'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '0',                  'DP': '0',  'Cost': '50',     'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'StickyFoam Discharger',             'Drop-Down Name': 'StickyFoam Discharger',                             'Ammo Type': 'Normal',                      'Abbv': 'SfD',                         'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '0',                  'DP': '0',  'Cost': '75',     'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'StickyFoam Neutralizer Discharger', 'Drop-Down Name': 'StickyFoam Neutralizer Discharger',                 'Ammo Type': 'Normal',                      'Abbv': 'SfND',                        'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '0',                  'DP': '0',  'Cost': '200',    'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)
        entry_dict: dict = {'Weapon Name': 'Tear Gas Discharger',               'Drop-Down Name': 'Tear Gas Discharger',                               'Ammo Type': 'Normal',                      'Abbv': 'TGD',                         'Effect': '1/2 inchx1',          'To-Hit': '0',      'Dam': '',                   'DP': '0',  'Cost': '75',     'Weight': '5',    'Space': '0',            'Shots': '0',  'Shot Cost': '0',     'Shot Weight': '0'     ,'Loaded Cost': '0',      'Loaded Weight': '0',    'Mag Cost': '0',     'Mag Weight': '0'}
        self.weapons_dischargers_list.append(entry_dict)

    def add_weapon_facing_dropdown(self, canvas_type, column_val, row_val):
        """ Generic function to create facings for weapon rows"""
        facing = tk.StringVar()
        facing.set("Facing")
        options = ["Facing", "Front", "Back", "Left", "Right", "Top", "Underbody"]
        # Create the dropdown widget
        dropdown = ttk.OptionMenu(canvas_type, facing, "Facing", *options) #filled elsewhere
        dropdown.grid(column=column_val, row=row_val, sticky="w")
        facing.trace_add("write", lambda *trace_args, r=row_val: (self.recalculate()))
        return facing, "dropdown"

    def load_accessories_processing_list(self):
        self.accessories_processing_list: list = []
        for i in range(len(self.accessory_dropdown_string_vars)):
            entry_dict: dict = {
                0: self.accessory_dropdown_string_vars[i],
                1: self.accessory_cost_label_objects[i],
                2: self.accessory_weight_label_objects[i],
                3: self.accessory_qty_string_vars[i],
                4: self.accessory_hc_string_vars[i],
            }
            self.accessories_processing_list.append(entry_dict)

    def accessories_special_processing(self):
        """ Examine each Accessories line for any special processing.
            Examples include:
            1) Ramplate value is based off of allocated front armor
            2) HD SHocks/HD Brakes cost is based on number of tires
            3) Active Suspension raises HC
            4) Front WheelGuards lowers HC
            5) Spoiler/Airdram raises HC if there's two of them"""
        hc_needs_update: bool = False
        local_armor_cost:         float = float(self.label_hidden_body_armor_cost.cget("text"))
        local_armor_weight:       float = float(self.label_hidden_body_armor_weight.cget("text"))
        local_outer_armor_cost:   float = float(self.label_hidden_outer_armor_cost.cget("text"))
        local_outer_armor_weight: float = float(self.label_hidden_outer_armor_weight.cget("text"))
        local_inner_armor_cost:   float = float(self.label_hidden_inner_armor_cost.cget("text"))
        local_inner_armor_weight: float = float(self.label_hidden_inner_armor_weight.cget("text"))
        local_outer_front_armor:    int = self.to_int(self.var_outer_front_armor_allocation_qty.get())
        local_inner_front_armor:    int = self.to_int(self.var_inner_front_armor_allocation_qty.get())

        total_tire_qty: int = self.to_int(self.var_front_tire_qty.get())
        total_tire_qty = total_tire_qty + self.to_int(self.var_rear_tire_qty.get())
        outer_armor_selection: str = self.label_hidden_outer_armor_selection.cget("text")
        inner_armor_selection: str = self.label_hidden_inner_armor_selection.cget("text")

        # --- FIX: zero every row's hidden HC before re-scanning, so a row that ---
        # --- previously contributed HC (e.g. was Active Suspension) but has ---
        # --- since changed accessory doesn't keep contributing a stale value. ---
        for hc_var in self.accessory_hc_string_vars:
            hc_var.set("0")

        count_htm_hdhtm: int = 0
        count_active_suspensions: int = 0
        count_ramplate: int = 0
        count_turrets: int = 0
        count_spoiler_airdam: int = 0
        count_overdrive: int = 0
        count_hd_shocks: int = 0
        count_hd_brakes: int = 0
        self.load_accessories_processing_list()
        for entry in self.accessories_processing_list:
            selected_value = entry[0]
            selected_cost_label = entry[1]
            selected_weight_label = entry[2]
            selected_qty = entry[3]
            selected_hidden_hc = entry[4]
            name: str = selected_value.get()
            qty: int = self.to_int(selected_qty.get())
            if qty > 0: #don't bother looking at this if the qty is zero, just move on
                match name:
                    #HC adjustment
                    case "Active Suspension":
                        selected_hidden_hc.set("1")
                        count_active_suspensions += 1
                        hc_needs_update = True #self.hc_addition()
                    case "Wheelguards, Front - Plastic":
                        local_armor_cost_factor: float = 0.0
                        local_armor_weight_factor: float = 0.0
                        if outer_armor_selection.find("Plastic") > -1:
                            local_armor_cost_factor = local_outer_armor_cost
                            local_armor_weight_factor = local_outer_armor_weight
                        elif inner_armor_selection.find("Plastic") > -1:
                            local_armor_cost_factor = local_inner_armor_cost
                            local_armor_weight_factor = local_inner_armor_weight
                        item_cost: float = local_armor_cost_factor * 10.0 * qty
                        item_weight: float = local_armor_weight_factor * 4.0 * qty
                        selected_cost_label.configure(text=self.float_to_str(item_cost))
                        selected_weight_label.configure(text=self.float_to_str(item_weight))
                        selected_hidden_hc.set("-1")
                        hc_needs_update = True #self.hc_addition()
                    case "Wheelguards, Front - MET":
                        local_armor_cost_factor: float = 0.0
                        local_armor_weight_factor: float = 0.0
                        if outer_armor_selection.find("MET") > -1:
                            local_armor_cost_factor = local_outer_armor_cost
                            local_armor_weight_factor = local_outer_armor_weight
                        elif inner_armor_selection.find("MET") > -1:
                            local_armor_cost_factor = local_inner_armor_cost
                            local_armor_weight_factor = local_inner_armor_weight
                        item_cost: float = local_armor_cost_factor * 10.0 * qty
                        item_weight: float = local_armor_weight_factor * 4.0 * qty
                        selected_cost_label.configure(text=self.float_to_str(item_cost))
                        selected_weight_label.configure(text=self.float_to_str(item_weight))
                        selected_hidden_hc.set("-1")
                        hc_needs_update = True #self.hc_addition()
                    case "Wheelguards, Rear - Plastic" | "Wheelhubs":
                        local_armor_cost_factor: float = 0.0
                        local_armor_weight_factor: float = 0.0
                        if outer_armor_selection.find("Plastic") > -1:
                            local_armor_cost_factor = local_outer_armor_cost
                            local_armor_weight_factor = local_outer_armor_weight
                        elif inner_armor_selection.find("Plastic") > -1:
                            local_armor_cost_factor = local_inner_armor_cost
                            local_armor_weight_factor = local_inner_armor_weight
                        item_cost: float = local_armor_cost_factor * 10.0 * qty
                        item_weight: float = local_armor_weight_factor * 4.0 * qty
                        selected_cost_label.configure(text=self.float_to_str(item_cost))
                        selected_weight_label.configure(text=self.float_to_str(item_weight))
                    case "Wheelguards, Rear - Metal" | "Wheelhubs - Metal":
                        local_armor_cost_factor: float = 0.0
                        local_armor_weight_factor: float = 0.0
                        if outer_armor_selection.find("MET") > -1:
                            local_armor_cost_factor = local_outer_armor_cost
                            local_armor_weight_factor = local_outer_armor_weight
                        elif inner_armor_selection.find("MET") > -1:
                            local_armor_cost_factor = local_inner_armor_cost
                            local_armor_weight_factor = local_inner_armor_weight
                        item_cost: float = local_armor_cost_factor * 10.0 * qty
                        item_weight: float = local_armor_weight_factor * 4.0 * qty
                        selected_cost_label.configure(text=self.float_to_str(item_cost))
                        selected_weight_label.configure(text=self.float_to_str(item_weight))
                    #Cost/Weight adjusted by tire count
                    case "Heavy-duty Brakes":
                        selected_cost_label.configure(text=str(total_tire_qty * 100))
                        count_hd_brakes += qty
                    case "Heavy-duty Shock Absorbers":
                        selected_cost_label.configure(text=str(total_tire_qty * 400))
                        selected_weight_label.configure(text=str(total_tire_qty * 5))
                        count_hd_shocks += qty
                    case "High Torque Motors (HTM)":
                        selected_cost_label.configure(text=str(total_tire_qty * 100))
                        count_htm_hdhtm += qty
                    case "High Torque Motors, Heavy Duty (HDHTM)":
                        selected_cost_label.configure(text=str(total_tire_qty * 200))
                        count_htm_hdhtm += qty
                    case "Overdrive":
                        selected_cost_label.configure(text=str(total_tire_qty * 100))
                        count_overdrive += qty
                    #Cost/weight adjusted by front armor count
                    case "Ramplate":
                        #cost = front armor cost * 1.5
                        #weight = front armor weight * .5
                        total_ramplate_cost: float = float(1.5 * (local_armor_cost * local_outer_armor_cost * local_outer_front_armor + local_armor_cost * local_inner_armor_cost * local_inner_front_armor))
                        total_ramplate_weight: float = float(0.5 * (local_armor_weight * local_outer_armor_weight * local_outer_front_armor + local_armor_weight * local_inner_armor_weight * local_inner_front_armor))
                        selected_cost_label.configure(text=self.float_to_str(total_ramplate_cost))
                        selected_weight_label.configure(text=self.float_to_str(total_ramplate_weight))
                        count_ramplate += qty
                    case "Spoiler/Airdam, Plastic" | "Spoiler/Airdam, Metal":
                        if name == "Spoiler/Airdam, Plastic":
                            material_keyword, cost_mult, weight_mult = "Plastic", 25.0, 10.0
                        else:
                            material_keyword, cost_mult, weight_mult = "MET", 10.0, 2.0
                    
                        local_armor_cost_factor: float = 0.0
                        local_armor_weight_factor: float = 0.0
                        if outer_armor_selection.find(material_keyword) > -1:
                            local_armor_cost_factor = local_outer_armor_cost
                            local_armor_weight_factor = local_outer_armor_weight
                        elif inner_armor_selection.find(material_keyword) > -1:
                            local_armor_cost_factor = local_inner_armor_cost
                            local_armor_weight_factor = local_inner_armor_weight
                    
                        item_cost: float = local_armor_cost * local_armor_cost_factor * cost_mult * qty
                        item_weight: float = local_armor_weight * local_armor_weight_factor * weight_mult * qty
                        selected_cost_label.configure(text=self.float_to_str(item_cost))
                        selected_weight_label.configure(text=self.float_to_str(item_weight))
                        count_spoiler_airdam += qty                    
                    case "Turret - Zero-space" | "Turret - One Space" | "Turret - Two-space" | \
                            "Turret - Three-space" | "Turret - Four-space" | \
                            "Turret - Pop-up - Zero-space" | "Turret - Pop-up - One-space" | \
                            "Turret - Pop-up - Two-space" | "Turret - Pop-up - Three-space" | \
                            "Turret - Pop-up - Four-space":
                       count_turrets += qty

        if hc_needs_update:
            self.hc_addition()

        if count_htm_hdhtm > 1:
            self.label_valid_accessories.configure(text="Too Many HTMs")
        elif count_active_suspensions > 1:
            self.label_valid_accessories.configure(text="Too Many Active Suspensions")
        elif count_ramplate > 1:
            self.label_valid_accessories.configure(text="Too Many Ramplates")
        elif count_spoiler_airdam > 2:
            self.label_valid_accessories.configure(text="Too Many Spoilers/Airdams")
        elif count_turrets > 1:
            self.label_valid_accessories.configure(text="Too Many Turrets")
        elif count_overdrive > 1:
            self.label_valid_accessories.configure(text="Too Many Overdrives")
        elif count_hd_shocks > 1:
            self.label_valid_accessories.configure(text="Too Many HD Shocks")
        elif count_hd_brakes > 1:
            self.label_valid_accessories.configure(text="Too Many HD Brakes")
        else:
            self.label_valid_accessories.configure(text="")

    def get_component_armor_dictionaries(self):
        self.component_armor_list = []
        entry_dict: dict = {"Component Armor": "Component Armor",                "Cost": "0",    "Weight": "0",   "Abbr": "None"}
        self.component_armor_list.append(entry_dict)
        entry_dict: dict = {"Component Armor": "Normal Plastic Component Armor", "Cost": "1",    "Weight": "1",   "Abbr": "Normal"}
        self.component_armor_list.append(entry_dict)
        entry_dict: dict = {"Component Armor": "FP Plastic Component Armor",     "Cost": "2",    "Weight": "1",   "Abbr": "FP"}
        self.component_armor_list.append(entry_dict)
        entry_dict: dict = {"Component Armor": "LR Plastic Component Armor",     "Cost": "1.1",  "Weight": "1.1", "Abbr": "LR"}
        self.component_armor_list.append(entry_dict)
        entry_dict: dict = {"Component Armor": "LRFP Plastic Component Armor",   "Cost": "2.5",  "Weight": "1.1", "Abbr": "LRFP"}
        self.component_armor_list.append(entry_dict)
        entry_dict: dict = {"Component Armor": "RP Plastic Component Armor",     "Cost": "2",    "Weight": "1",   "Abbr": "RP"}
        self.component_armor_list.append(entry_dict)
        entry_dict: dict = {"Component Armor": "RPFP Plastic Component Armor",   "Cost": "4",    "Weight": "1",   "Abbr": "RPFP"}
        self.component_armor_list.append(entry_dict)
        entry_dict: dict = {"Component Armor": "MET Component Armor",            "Cost": "2.5",  "Weight": "5",   "Abbr": "MET"}
        self.component_armor_list.append(entry_dict)
        entry_dict: dict = {"Component Armor": "LR MET Component Armor",         "Cost": "2.75", "Weight": "5",   "Abbr": "LR MET"}
        self.component_armor_list.append(entry_dict)

    def get_component_armor_options(self):
        options: list = []
        for entry in self.component_armor_list:
            component_armor_name: str = entry.get("Component Armor")
            options.append(component_armor_name)
        return options

    def get_personal_equipment_dictionaries(self):
        self.personal_equipment_list = []
        entry_dict: dict = {"Item": "Personal Equipment",                      "Cost": "0",    "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "- - - Melee Weapons - - -	",             "Cost": "0",    "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Axe",                                     "Cost": "50",   "GE": "3",   "Weight":   "4", "To-Hit": "9",   "Damage": "1d",     "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Bowie Knife / Bayonet",                   "Cost": "50",   "GE": "1",   "Weight": "0.5", "To-Hit": "8",   "Damage": "1d-2",   "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Chainsaw",                                "Cost": "150",  "GE": "4",   "Weight":  "15", "To-Hit": "9",   "Damage": "1d+1",   "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Hatchet",                                 "Cost": "25",   "GE": "1",   "Weight":   "2", "To-Hit": "8",   "Damage": "1d-2",   "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Knife",                                   "Cost": "25",   "GE": "1",   "Weight": "0.5", "To-Hit": "5",   "Damage": "1d-4",   "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Machete",                                 "Cost": "75",   "GE": "2",   "Weight":   "3", "To-Hit": "7",   "Damage": "1d-3",   "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Spear",                                   "Cost": "50",   "GE": "3",   "Weight":   "5", "To-Hit": "7",   "Damage": "1d-2",   "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Sword",                                   "Cost": "200",  "GE": "2",   "Weight":   "3", "To-Hit": "7",   "Damage": "1d-1",   "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "",                                        "Cost": "0",    "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "- - - Firepower Weapons - - -",           "Cost": "0",    "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Portable Flamethrower",                   "Cost": "875",  "GE": "5",   "Weight":  "75", "To-Hit": "6",   "Damage": "1d",     "Shots": "5",  "CPS": "25",  "WPS": "5",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Portable Flamethrower, HT Fuel",          "Cost": "1250", "GE": "5",   "Weight":  "87.5", "To-Hit": "6", "Damage": "1d+2",   "Shots": "5",  "CPS": "100", "WPS": "7.5", "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Portable StickyFoam Sprayer",             "Cost": "1100", "GE": "5",   "Weight":  "110", "To-Hit": "6",  "Damage": "*",      "Shots": "10", "CPS": "30",  "WPS": "2",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Grenade Launcher",                        "Cost": "300",  "GE": "2",   "Weight":  "11", "To-Hit": "7",   "Damage": "",       "Shots": "5",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Rifle Launching for Grenade",             "Cost": "150",  "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Under-Barrel Grenade Launcher",           "Cost": "200",  "GE": "1",   "Weight":   "8", "To-Hit": "7",   "Damage": "",       "Shots": "1",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Laser LAW",                               "Cost": "2000", "GE": "3",   "Weight":  "25", "To-Hit": "6",   "Damage": "3d",     "Shots": "1",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Laser VLAW",                              "Cost": "1500", "GE": "2",   "Weight":  "18", "To-Hit": "6",   "Damage": "2d",     "Shots": "1",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Laser Rifle",                             "Cost": "4500", "GE": "2",   "Weight":  "10", "To-Hit": "6",   "Damage": "1d",     "Shots": "2",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Laser Rifle Power Pack",                  "Cost": "1000", "GE": "3",   "Weight":  "30", "To-Hit": "0",   "Damage": "",       "Shots": "20", "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "AV Rifle",                                "Cost": "650",  "GE": "3",   "Weight":  "25", "To-Hit": "8",   "Damage": "1d",     "Shots": "10", "CPS": "5",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Heavy AV Rifle",                          "Cost": "900",  "GE": "4",   "Weight":  "30", "To-Hit": "8",   "Damage": "1d+3",   "Shots": "10", "CPS": "10",  "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Assault Rifle",                           "Cost": "550",  "GE": "3",   "Weight":  "12", "To-Hit": "7",   "Damage": "1d+1",   "Shots": "10", "CPS": "15",  "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Assault Rifle w/HP Ammo",                 "Cost": "700",  "GE": "3",   "Weight":  "12", "To-Hit": "7",   "Damage": "1d+2",   "Shots": "10", "CPS": "30",  "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Gauss Rifle",                             "Cost": "1800", "GE": "2",   "Weight":   "9", "To-Hit": "6",   "Damage": "1d",     "Shots": "20", "CPS": "15",  "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Needle Gun",                              "Cost": "120",  "GE": "2",   "Weight":   "6", "To-Hit": "6",   "Damage": "",       "Shots": "20", "CPS": "1",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Rifle",                                   "Cost": "140",  "GE": "2",   "Weight":  "10", "To-Hit": "7",   "Damage": "3 hits", "Shots": "20", "CPS": "1",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Rifle w/HP Ammo",                         "Cost": "160",  "GE": "2",   "Weight":  "10", "To-Hit": "7",   "Damage": "4 hits", "Shots": "20", "CPS": "2",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Shotgun",                                 "Cost": "130",  "GE": "2",   "Weight":   "8", "To-Hit": "6",   "Damage": "2 hits", "Shots": "10", "CPS": "1",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Double-Barrel Shotgun",                   "Cost": "220",  "GE": "3",   "Weight":  "12", "To-Hit": "6",   "Damage": "2 hits", "Shots": "10", "CPS": "1",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Stun Gun",                                "Cost": "750",  "GE": "2",   "Weight":  "15", "To-Hit": "7",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Submachine Gun",                          "Cost": "370",  "GE": "2",   "Weight":   "9", "To-Hit": "6",   "Damage": "1d",     "Shots": "10", "CPS": "12",  "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Submachine Gun w/HP Ammo",                "Cost": "490",  "GE": "2",   "Weight":   "9", "To-Hit": "6",   "Damage": "1d+1",   "Shots": "10", "CPS": "24",  "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Derringer",                               "Cost": "31",   "GE": "0",   "Weight": "0.5", "To-Hit": "8",   "Damage": "2 hits", "Shots": "1",  "CPS": "1",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Light Pistol",                            "Cost": "83",   "GE": "1",   "Weight":   "1", "To-Hit": "8",   "Damage": "1 hit",  "Shots": "8",  "CPS": "1",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Light Pistol with HP Ammo",               "Cost": "91",   "GE": "1",   "Weight":   "1", "To-Hit": "8",   "Damage": "2 hits", "Shots": "8",  "CPS": "2",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Heavy Pistol",                            "Cost": "108",  "GE": "1",   "Weight":   "3", "To-Hit": "7",   "Damage": "2 hits", "Shots": "8",  "CPS": "1",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Heavy Pistol with HP Ammo",               "Cost": "116",  "GE": "1",   "Weight":   "3", "To-Hit": "7",   "Damage": "3 hits", "Shots": "8",  "CPS": "2",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Gauss Pistol",                            "Cost": "600",  "GE": "1",   "Weight":   "2", "To-Hit": "6",   "Damage": "1d-2",   "Shots": "20", "CPS": "5",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Gauss Pistol Power Pack",                 "Cost": "1000", "GE": "3",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Needle Pistol",                           "Cost": "50",   "GE": "1",   "Weight":   "2", "To-Hit": "7",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Machine Pistol",                          "Cost": "322",  "GE": "1",   "Weight":   "5", "To-Hit": "7",   "Damage": "1d-2",   "Shots": "6",  "CPS": "12",  "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Handheld Flare Launcher",                 "Cost": "350",  "GE": "1",   "Weight":   "6", "To-Hit": "0",   "Damage": "",       "Shots": "5",  "CPS": "10",  "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Bazooka",                                 "Cost": "1550", "GE": "4",   "Weight":  "20", "To-Hit": "8",   "Damage": "3d",     "Shots": "1",  "CPS": "50",  "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Bazooka w/AP Ammo",                       "Cost": "1575", "GE": "4",   "Weight":  "20", "To-Hit": "8",   "Damage": "3d+3",   "Shots": "1",  "CPS": "75",  "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Gyroslugger, 1 barrel",                   "Cost": "1200", "GE": "2",   "Weight":  "14", "To-Hit": "8",   "Damage": "",       "Shots": "1",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Gyroslugger, 2 barrel",                   "Cost": "1500", "GE": "3",   "Weight":  "18", "To-Hit": "8",   "Damage": "",       "Shots": "2",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Under-Barrel Gyroslugger",                "Cost": "1200", "GE": "1",   "Weight":   "8", "To-Hit": "8",   "Damage": "",       "Shots": "1",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "LAW",                                     "Cost": "500",  "GE": "2",   "Weight":  "20", "To-Hit": "8",   "Damage": "2d",     "Shots": "1",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "LAW w/AP Ammo",                           "Cost": "750",  "GE": "2",   "Weight":  "20", "To-Hit": "8",   "Damage": "2d+2",   "Shots": "1",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "VLAW",                                    "Cost": "200",  "GE": "1",   "Weight":  "10", "To-Hit": "8",   "Damage": "1d",     "Shots": "1",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "VLAW w/AP Ammo",                          "Cost": "300",  "GE": "1",   "Weight":  "10", "To-Hit": "8",   "Damage": "1d+1",   "Shots": "1",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "M-P Rocket Launcher",                     "Cost": "1000", "GE": "6",   "Weight":  "35", "To-Hit": "9",   "Damage": "2d",     "Shots": "4",  "CPS": "50",  "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "M-P Rocket Launcher w/AP Ammo",           "Cost": "1100", "GE": "6",   "Weight":  "35", "To-Hit": "9",   "Damage": "2d+2",   "Shots": "4",  "CPS": "75",  "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Portable Micromissile Launcher",          "Cost": "900",  "GE": "5",   "Weight":  "30", "To-Hit": "8",   "Damage": "1d",     "Shots": "8",  "CPS": "30",  "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Portable Micromissile Launcher, AP Ammo", "Cost": "1140", "GE": "5",   "Weight":  "30", "To-Hit": "8",   "Damage": "1d+1",   "Shots": "8",  "CPS": "45",  "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)                        #Loaded
        entry_dict: dict = {"Item": "Stinger SAM",                             "Cost": "1000", "GE": "5",   "Weight":  "30", "To-Hit": "7/9", "Damage": "4d",     "Shots": "1",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Stinger SAM w/AP Ammo",                   "Cost": "1500", "GE": "5",   "Weight":  "30", "To-Hit": "7/9", "Damage": "4d+4",   "Shots": "1",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "",                                        "Cost": "0",    "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "- - - Grenades - - -",                    "Cost": "0",    "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Concussion Grenade",                      "Cost": "40",   "GE": "1",   "Weight":   "1", "To-Hit": "0",   "Damage": "Spec.",  "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "See table in UACFH, page 134"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Explosive Grenade",                       "Cost": "25",   "GE": "1",   "Weight":   "1", "To-Hit": "0",   "Damage": "1d",	  "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "1d to vehicles within 1 inch, 1d to all else within 2 inches"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Fake Grenade",                            "Cost": "5",    "GE": "1",   "Weight":   "1", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Flaming Oil Grenade",                     "Cost": "75",   "GE": "1",   "Weight":   "1", "To-Hit": "0",   "Damage": "1d-2",	  "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "Creates 1/2 inch x 1/2 inch slick, ignites after 1 phase"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "High-Temp Flaming Oil Grenade",           "Cost": "300",  "GE": "1",   "Weight":   "1", "To-Hit": "0",   "Damage": "1d",	  "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "Creates 1/2 inch x 1/2 inch slick, ignites after 1 phase"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Flash Grenade",                           "Cost": "150",  "GE": "1",   "Weight":   "1", "To-Hit": "0",   "Damage": "Blind",  "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "2 inch  range, blinds for 2 seconds at night. No day effect"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Flechette Grenade",                       "Cost": "20",   "GE": "1",   "Weight":   "1", "To-Hit": "0",   "Damage": "1d",	  "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "1d to peds in 2 inch range, no dmg to vehicles or tires"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Foam Grenade",                            "Cost": "30",   "GE": "1",   "Weight":   "1", "To-Hit": "0",   "Damage": "",		  "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "1 on 1d6 to put out fire if 1/2 inch from fire; cumulative ea."}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Paint Grenade",                           "Cost": "20",   "GE": "1",   "Weight":   "1", "To-Hit": "0",   "Damage": "Paint",  "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "1 inch x 1 inch standard paint cloud"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Smoke Grenade",                           "Cost": "20",   "GE": "1",   "Weight":   "1", "To-Hit": "0",   "Damage": "Smoke",  "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "1 inch x 1 inch standard smoke cloud"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Tear Gas Grenade",                        "Cost": "30",   "GE": "1",   "Weight":   "1", "To-Hit": "0",   "Damage": "Tgas",	  "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "1 inch x 1 inch Tear gas cloud; see rules in UACFG page 135"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Thermite Grenade",                        "Cost": "100",  "GE": "1",   "Weight":   "1", "To-Hit": "0",   "Damage": "1d",     "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "1/2 inch range; does full damage to everything; Burn: 2/1"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "White Phosphorus Grenade",                "Cost": "75",   "GE": "1",   "Weight":   "1", "To-Hit": "0",   "Damage": "1d",     "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "1/2 dam. To vehicles; Burn:2/1; leaves 1/2x1/2 HS cloud"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Impact Fuse",                             "Cost": "50",   "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "",                                        "Cost": "0",    "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "- - - GyroSlugger Ammo - - -",            "Cost": "0",    "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Standard Gyro Round",                     "Cost": "100",  "GE": "1",   "Weight":   "0", "To-Hit": "0",   "Damage": "2d",     "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "AP Gyro Round",                           "Cost": "150",  "GE": "1",   "Weight":   "0", "To-Hit": "0",   "Damage": "2d+2",   "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "HESH Gyro Round",                         "Cost": "250",  "GE": "1",   "Weight":   "0", "To-Hit": "0",   "Damage": "2d",     "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Incendiary Gyro Round",                   "Cost": "300",  "GE": "1",   "Weight":   "0", "To-Hit": "0",   "Damage": "1d",     "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "Burst Effect, Burn: 2/1"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Flare Gyro Round",                        "Cost": "50",   "GE": "1",   "Weight":   "0", "To-Hit": "0",   "Damage": "1/2d",   "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "Lights 10 inch radius; burn 1/0"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Smoke Gyro Round",                        "Cost": "50",   "GE": "1",   "Weight":   "0", "To-Hit": "0",   "Damage": "Smoke",  "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "1 inch x 1 inch standard smoke cloud"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Paint Gyro Round",                        "Cost": "100",  "GE": "1",   "Weight":   "0", "To-Hit": "0",   "Damage": "Paint",  "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "1 inch x 1 inch standard paint cloud"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "",                                        "Cost": "0",    "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "- - - Equipment - - -",                   "Cost": "0",    "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Ammo Clip",                               "Cost": "50",   "GE": "0.5", "Weight":   "1", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "Must buy ammo separately"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "SMG and GL Ammo Clip",                    "Cost": "50",   "GE": "1",   "Weight":   "2", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "Must buy ammo separately"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Extended Ammo Clip",                      "Cost": "80",   "GE": "1",   "Weight":   "1", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "Must buy ammo separately, holds 2x normal ammo"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "SMG Extended Ammo Clip",                  "Cost": "80",   "GE": "2",   "Weight":   "2", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "Must buy ammo separately, holds 2x normal ammo"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Anti-Toxin Kit",                          "Cost": "25",   "GE": "0.5", "Weight": "0.5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Backpack",                                "Cost": "40",   "GE": "5",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "Carries 5 extra GE"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Arm. Battle Vest/BA Combo",               "Cost": "475",  "GE": "3",   "Weight":  "15", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Battle Vest",                             "Cost": "75",   "GE": "3",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "Holds 1 pistol, 2 grenades, 2 ammo clips, 1 knife."}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Battle Vest, Armored",                    "Cost": "225",  "GE": "3",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "Same as BV, +3 DP, takes damage on 1-4 on 1d"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Body Armor",                              "Cost": "250",  "GE": "0",   "Weight":  "10", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "+3DP"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Body Armor, Blended",                     "Cost": "750",  "GE": "5",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "+3DP, looks like normal clothing"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Body Armor, Improved",                    "Cost": "1500", "GE": "1",   "Weight":  "25", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "+6DP; reflex reduced by 1"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Body Armor, Improved, Blended",           "Cost": "5000", "GE": "1",   "Weight":  "10", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "+6DP; reflex reduced by 1', looks like clothing"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Impact Armor",                            "Cost": "2000", "GE": "1",   "Weight":  "25", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "+6DP, protects against collisions and falls"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Spiked Armor",                            "Cost": "100",  "GE": "1",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Duellist's Shades",                       "Cost": "25",   "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "Acts like tinted windshield"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Fireproof Suit",                          "Cost": "500",  "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Flak Jacket",                             "Cost": "150",  "GE": "3",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "+3DP on 1-4 on 1d; Can wear over body armor"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Folding Stock",                           "Cost": "10",   "GE": "1",   "Weight":   "3", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Gas Mask",                                "Cost": "30",   "GE": "1",   "Weight":   "3", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Gas Mask, No Paint",                      "Cost": "50",   "GE": "1",   "Weight":   "3", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Hazard Detector",                         "Cost": "250",  "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "IFF Sender	100",                          "Cost": "1",    "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "IR Goggles",                              "Cost": "750",  "GE": "1",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Laser Targeting Scope",                   "Cost": "500",  "GE": "1",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "+1 to hit; may be tuned to rockets"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Light Intensifier Goggles",               "Cost": "300",  "GE": "1",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Light Intensifier Goggles/Gas Mask",      "Cost": "400",  "GE": "1",   "Weight":   "3", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Limpet Mine",                             "Cost": "60",   "GE": "1",   "Weight":   "3", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "1d+1 damage"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Limpet Mine, Heavy",                      "Cost": "250",  "GE": "2",   "Weight":  "10", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "3d damage"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Medikit",                                 "Cost": "1000", "GE": "0",   "Weight":  "50", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "3 DP, 50 lbs; takes 1 vehicular space"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Portable Medikit",                        "Cost": "750",  "GE": "3",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "Worn like a backpack"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Mini-Mechanic",                           "Cost": "50",   "GE": "1",   "Weight": "0.5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Pedestrian Chaff Discharger",             "Cost": "75",   "GE": "2",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Pedestrian Fake Discharger",              "Cost": "30",   "GE": "2",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Pedestrian Flame Cloud Discharger",       "Cost": "175",  "GE": "2",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Pedestrian Flaming Oil Discharger",       "Cost": "125",  "GE": "2",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Pedestrian FO Discharger, Hi-temp Fuel",  "Cost": "500",  "GE": "2",   "Weight":   "8", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Pedestrian Flechette Discharger",         "Cost": "75",   "GE": "2",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Pedestrian Foam Discharger",              "Cost": "50",   "GE": "2",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Pedestrian Hot Smoke Discharger",         "Cost": "90",   "GE": "2",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Pedestrian Ice Discharger",               "Cost": "100",  "GE": "2",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Pedestrian Oil Discharger",               "Cost": "75",   "GE": "2",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Pedestrian Paint Discharger",             "Cost": "65",   "GE": "2",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Pedestrian Point Defense Discharger",     "Cost": "125",  "GE": "2",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Pedestrian Sand Discharger",              "Cost": "50",   "GE": "2",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Pedestrian Smoke Discharger",             "Cost": "75",   "GE": "2",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Pedestrian Tear Gas Discharger",          "Cost": "100",  "GE": "2",   "Weight":   "5", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Portable Fire Extiguisher",               "Cost": "150",  "GE": "3",   "Weight":  "20", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "Puts out fire on a 1-2 on 1d6"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Portable Searchlight",                    "Cost": "100",  "GE": "2",   "Weight":   "4", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Riot Shield",                             "Cost": "750",  "GE": "3",   "Weight":  "25", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "7DP when carried protects on 1-4 on 1d6"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Tinted Goggles",                          "Cost": "20",   "GE": "0",   "Weight":   "0", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": "Acts as tinted windshield"}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Tool Kit",                                "Cost": "600",  "GE": "6",   "Weight":  "40", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)
        entry_dict: dict = {"Item": "Walkie Talkie",                           "Cost": "250",  "GE": "1",   "Weight":   "2", "To-Hit": "0",   "Damage": "",       "Shots": "0",  "CPS": "0",   "WPS": "0",   "Notes": ""}
        self.personal_equipment_list.append(entry_dict)

    def get_personal_equipment_options(self):
        options: list = []
        for entry in self.personal_equipment_list:
            personal_equipment_name: str = entry.get("Item")
            options.append(personal_equipment_name)
        return options

    def facing_compilations(self) -> str:
        """
        Calculates and validates maximum allowable weapon space configurations per individual vehicle facing.
        Safely tracks initialized attributes and StringVars to avoid startup calculation loop crashes.
        """
        return_facing: str = ""
        
        # Execute safe, timing-isolated extractions
        try:
            body_spaces: int = self.to_int(self.label_body_spaces.cget("text"))
        except tk.TclError:
            body_spaces = 0
        try:
            cargo_spaces: int = self.to_int(self.label_hidden_cargo_spaces.cget("text"))
        except tk.TclError:
            cargo_spaces = 0
        try:
            modification_spaces: int = self.to_int(self.label_modificiation_space.cget("text"))
        except tk.TclError:
            modification_spaces = 0
        try:
            modification_cargo_spaces: int = self.to_int(self.label_hidden_modification_cargo_space.cget("text"))
        except tk.TclError:
            modification_cargo_spaces = 0
        # Calculate structural space thresholds cleanly using your 13 space metric baseline
        total_allowable_per_facing = int((body_spaces + cargo_spaces - modification_spaces - modification_cargo_spaces) / 3)
        facings_list: list = []

        # 2. SAFE PASS ONE: Dynamic processing for the 10 Weapon Row facings
        loop_max = len(self.weapon_spaces_label_objects)
        for loop_index in range(0,loop_max):
            space_obj = self.weapon_spaces_label_objects[loop_index]
            facing_obj = self.weapon_mount_dropdown_string_vars[loop_index]
            facing_str = facing_obj.get()
            space_val = float(space_obj.cget("text"))
            facings_list.append({facing_str: space_val})

        # 5. AGGREGATION PASS: Tally up cumulative space metrics per vehicle side location
        front_facing:  float = 0.0
        back_facing:   float = 0.0
        left_facing:   float = 0.0
        right_facing:  float = 0.0
        top_facing:    float = 0.0
        bottom_facing: float = 0.0
        
        for facing_entry in facings_list:
            for facing, spaces in facing_entry.items():
                match facing:
                    case "Front":  front_facing += spaces
                    case "Back":   back_facing += spaces
                    case "Left":   left_facing += spaces
                    case "Right":  right_facing += spaces
                    case "Top":    top_facing += spaces
                    case "Bottom" | "Underbody": bottom_facing += spaces

        # 6. CONSTRAINT ENFORCEMENT: Evaluate space boundaries safely
        if front_facing > total_allowable_per_facing:
            return_facing = "Too Many Front Spaces"
        elif back_facing > total_allowable_per_facing:
            return_facing = "Too Many Back Spaces"
        elif left_facing > total_allowable_per_facing:
            return_facing = "Too Many Left Spaces"
        elif right_facing > total_allowable_per_facing:
            return_facing = "Too Many Right Spaces"
        elif top_facing > total_allowable_per_facing:
            return_facing = "Too Many Top Spaces"
        elif bottom_facing > total_allowable_per_facing:
            return_facing = "Too Many Bottom Spaces"
            
        return return_facing

    def show_gas_engine_options(self):
        self.label_gas_header.grid(              column=self.grid_col_item,          row=self.grid_row_gas_engine_mods, sticky="w")
        self.check_engine_gas_super_charger.grid(column=self.grid_col_qty,           row=self.grid_row_gas_engine_mods, sticky="w", columnspan=6)
        self.check_engine_gas_vp_turbo.grid(     column=self.grid_col_cost,          row=self.grid_row_gas_engine_mods, sticky="w", columnspan=6)
        self.check_engine_gas_tube_headers.grid( column=self.grid_col_dp,            row=self.grid_row_gas_engine_mods, sticky="w", columnspan=3)
        self.check_engine_gas_blue_print.grid(   column=self.grid_col_power_factors, row=self.grid_row_gas_engine_mods, sticky="w")
        self.check_engine_gas_turbo.grid(        column=self.grid_col_base_mpg,      row=self.grid_row_gas_engine_mods, sticky="w")
        self.gas_tank_dropdown.grid(             column=self.grid_col_item,          row=self.grid_row_gas_tank, sticky="w")
        self.label_gas_tank_cost.grid(           column=self.grid_col_cost,          row=self.grid_row_gas_tank, sticky="w")
        self.label_gas_tank_weight.grid(         column=self.grid_col_weight,        row=self.grid_row_gas_tank, sticky="w")
        self.label_gas_tank_space.grid(          column=self.grid_col_spaces,        row=self.grid_row_gas_tank, sticky="w")
        self.label_gas_tank_dp.grid(             column=self.grid_col_dp,            row=self.grid_row_gas_tank, sticky="w")
        self.entry_gas_gallon_qty.grid(          column=self.grid_col_qty,           row=self.grid_row_gas_tank, sticky="w")
        self.button_gas_qty_up.grid(             column=self.grid_left_up_button,    row=self.grid_row_gas_tank, sticky="w")
        self.button_gas_qty_down.grid(           column=self.grid_left_down_button,  row=self.grid_row_gas_tank, sticky="w")

    def hide_gas_engine_options(self):
        self.check_engine_gas_super_charger.grid_forget()
        self.check_engine_gas_vp_turbo.grid_forget()
        self.check_engine_gas_tube_headers.grid_forget()
        self.check_engine_gas_blue_print.grid_forget()
        self.check_engine_gas_turbo.grid_forget()
        self.label_gas_header.grid_forget()
        if self.gas_tank_dropdown is not None:
            self.gas_tank_dropdown.grid_forget()
        self.label_gas_tank_cost.grid_forget()
        self.label_gas_tank_weight.grid_forget()
        self.label_gas_tank_space.grid_forget()
        self.label_gas_tank_dp.grid_forget()
        self.entry_gas_gallon_qty.grid_forget()
        self.button_gas_qty_up.grid_forget()
        self.button_gas_qty_down.grid_forget()

    def show_electric_engine_options(self):
        self.label_electric_header.grid(                   column=self.grid_col_item,       row=self.grid_row_electric_mods, sticky="w")
        self.check_engine_electric_super_conductors.grid(  column=self.grid_col_qty,        row=self.grid_row_electric_mods, sticky="w", columnspan=6)
        self.check_engine_electric_platnium_catalysts.grid(column=self.grid_col_cost,       row=self.grid_row_electric_mods, sticky="w", columnspan=3)
        self.check_engine_electric_extra_power_cells.grid( column=self.grid_col_max_weight, row=self.grid_row_electric_mods, sticky="w", columnspan=6)

    def hide_electric_engine_options(self):
        self.label_electric_header.grid_forget()
        self.check_engine_electric_super_conductors.grid_forget()
        self.check_engine_electric_platnium_catalysts.grid_forget()
        self.check_engine_electric_extra_power_cells.grid_forget()

    def make_pdf(self, input_dict: dict):
        """Create PDF output suitable for printing and use in gameday"""
        now_time: datetime = datetime.now()
        pdf_output_file_name: str = f".\\output_{now_time.strftime("%Y%m%d%H%M%S")}.pdf"
        # Create a PDF object
        pdf = FPDF()
        pdf.set_fill_color(r=200, g=200, b=200) # gray?
        pdf.set_auto_page_break(auto=True, margin=5)
        #s Add a page
        pdf.add_page()


        self.set_constants()
        self.draw_header(pdf)
        self.draw_body(pdf, input_dict)
        self.draw_section_borders(pdf)
    
        # --- Compute every section's row count ONCE, up front ---
        weapon_rows = len(self.sub_weapon_dropdown_string_vars)
        accessory_rows = math.ceil(len(self.accessory_dropdown_string_vars) / 2)
        accessory_rows += len(self.accessory_extra_lines(pdf, input_dict))  # targeting computers and links print in the accessory box too
        ca_rows = len(self.ca_dropdown_string_vars)
    
        # --- Lay out the right column, chaining start rows off each section's actual count ---
        right_row = 7
        self.draw_weapons_border(pdf, right_row, weapon_rows)
        self.draw_weapons(pdf, input_dict, start_row=right_row)  # +1 for the section header
        right_row = right_row + weapon_rows + 1
    
        self.draw_accessories_border(pdf, right_row, accessory_rows)
        self.draw_accessories(pdf, input_dict, start_row=right_row)
        right_row = right_row + 2 + accessory_rows
        self.draw_speed(pdf, input_dict, start_row=right_row + 1)
    
        self.draw_car_image(pdf, input_dict)
        # --- Left column, same pattern ---
        left_row = 16
        if ca_rows > 0:
            self.draw_ca_border(pdf, left_row, ca_rows)
            self.draw_ca(pdf, input_dict, start_row=left_row)
            left_row = left_row + 1 + ca_rows
    
        left_row = self.draw_engine(pdf, input_dict, start_row=left_row)
        left_row = self.draw_tires(pdf, input_dict, start_row=left_row)
        left_row = self.draw_armor(pdf, input_dict, start_row=left_row)
        left_row = self.draw_notes(pdf, input_dict, start_row=left_row)
        left_row = self.draw_walkarounds(pdf, input_dict, start_row=left_row)
        self.end_pdf(pdf, pdf_output_file_name)

    def set_constants(self):
        """Set contants"""
        self.row_height:       int = 5
        self.col_left_edge:    int = 10
        self.col_ca_type:      int = 35
        self.col_ca_dp:        int = 70
        self.col_engine_dp:    int = 40
        self.col_engine_tank:  int = 50
        self.col_engine_tkdp:  int = 70
        self.col_middle_top:   int = 100
        self.col_left_armor:   int = 30
        self.col_middle_armor: int = 40
        self.col_middle_line:  int = 80
        self.col_facing:       int = 140
        self.col_to_hit:       int = 150
        self.col_damage:       int = 160
        self.col_ammo:         int = 180
        self.col_dp:           int = 180
        self.col_weapon_dp:    int = 190
        self.col_right_edge:   int = 190
        self.width_weapon_name:   int = 60
        self.width_weapon_facing: int = 20
        self.width_weapon_to_hit: int = 10
        self.width_weapon_damage: int = 20
        self.width_weapon_ammo:   int = 10
        self.width_weapon_dp:     int = 10
        self.row_top:             int = 10
        self.row_2:               int = self.row_top + self.row_height
        self.row_3:               int = self.row_2 + self.row_height
        self.row_4:               int = self.row_3 + self.row_height
        self.row_5:               int = self.row_4 + self.row_height
        self.row_car_image:       int = self.row_2 + self.row_height
        self.row_speed_top:       int = self.row_top + self.row_height * 34
        self.row_last:            int = self.row_top + self.row_height * 54

    def row_y(self, row_number: int) -> float:
        """Returns the Y coordinate for a given row number, counting from row_top as row 1."""
        return self.row_top + (row_number - 1) * self.row_height

    def draw_section_borders(self, pdf: FPDF):
        """Given an FPDF object, draw the section bordersbody section"""
        #Draw rectangles
        pdf.set_draw_color(0, 0, 0) # Set border color (RGB)
        pdf.rect(x=self.col_left_edge, y=self.row_top, w=self.col_right_edge, h=self.row_height, style="D") #CWVRS line
        pdf.rect(x=self.col_left_edge, y=self.row_2, w=self.col_middle_top, h=self.row_height, style="F") #Vehicle Name
        pdf.rect(x=self.col_middle_top+self.col_left_edge, y=self.row_2, w=self.col_right_edge-self.col_middle_top, h=self.row_height, style="F") #Club Name
        pdf.rect(x=self.col_left_edge, y=self.row_top, w=self.col_right_edge, h=self.row_last, style="D") #Outer frame
        pdf.rect(x=self.col_left_edge, y=self.row_top, w=self.col_middle_line-self.col_left_edge, h=self.row_last, style="D") #Outer frame

        #left column boxes
        pdf.rect(x=self.col_left_edge,  y=self.row_car_image, w=self.col_middle_line-self.col_left_edge, h=self.row_height*13, style="D") #car picture
    
    def draw_weapons_border(self, pdf: FPDF, start_row: int, row_count: int) -> int:
        header_row = start_row
        pdf.rect(x=self.col_middle_line, y=self.row_y(header_row),
                  w=self.col_right_edge - self.col_middle_line + self.col_left_edge,
                  h=self.row_height, style="F")
        detail_row = header_row + 1
        if row_count > 0:
            pdf.rect(x=self.col_middle_line, y=self.row_y(detail_row), w=self.width_weapon_name,   h=self.row_height * row_count, style="D")
            pdf.rect(x=self.col_facing,      y=self.row_y(detail_row), w=self.width_weapon_facing, h=self.row_height * row_count, style="D")
            pdf.rect(x=self.col_to_hit,      y=self.row_y(detail_row), w=self.width_weapon_to_hit, h=self.row_height * row_count, style="D")
            pdf.rect(x=self.col_damage,      y=self.row_y(detail_row), w=self.width_weapon_damage, h=self.row_height * row_count, style="D")
            pdf.rect(x=self.col_ammo,        y=self.row_y(detail_row), w=self.width_weapon_ammo,   h=self.row_height * row_count, style="D")
            pdf.rect(x=self.col_weapon_dp,   y=self.row_y(detail_row), w=self.width_weapon_dp,     h=self.row_height * row_count, style="D")
        return detail_row + row_count
    
    def draw_accessories_border(self, pdf: FPDF, start_row: int, row_count: int) -> int:
        header_row = start_row
        pdf.rect(x=self.col_middle_line, y=self.row_y(header_row),
                  w=self.col_right_edge - self.col_middle_line + self.col_left_edge,
                  h=self.row_height, style="F")
        detail_row = header_row + 1
        if row_count > 0:
            pdf.rect(x=self.col_middle_line, y=self.row_y(detail_row), w=self.col_right_edge-self.col_middle_line+self.col_left_edge, h=self.row_height*row_count, style="D") #Acc details
        return detail_row + row_count
    
    def draw_ca_border(self, pdf: FPDF, start_row: int, row_count: int) -> int:
        if row_count == 0:
            return start_row
        header_row = start_row
        pdf.rect(x=self.col_left_edge, y=self.row_y(header_row), w=self.col_middle_line - self.col_left_edge, h=self.row_height, style="F")
        detail_row = header_row + 1
        pdf.rect(x=self.col_left_edge, y=self.row_y(detail_row), w=self.col_middle_line - self.col_left_edge, h=self.row_height * row_count, style="D")
        return detail_row + row_count + 1 #include one for the header
    
    def draw_header(self, pdf: FPDF):
        """Given an FPDF object, draw the body section"""
        # Set font
        pdf.set_font("Helvetica", size=10)
        #Line printings
        pdf.cell(w = self.col_right_edge, h = self.row_height, text="Car Wars Vehicle Record Sheet", ln=True, align='C')
        pdf.set_font("Helvetica", size=8)

    def draw_body(self, pdf: FPDF, input_dict: dict):
        """Given an FPDF object and an input_dict, draw the body section"""
        pdf.cell(w = self.col_middle_top, h = self.row_height, ln=False, align='L', text="Vehicle Name:")
        pdf.cell(w = self.col_middle_top, h = self.row_height, ln=False, align='L', text="Club Name:")
        pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='C')

        line_text = f'Size: {input_dict.get("Body_Name", "")}'
        pdf.set_x(x=self.col_middle_line)
        pdf.cell(w = self.col_middle_top, h = self.row_height, ln=False, align='L', text=line_text)
        line_text = f'Weight: {input_dict.get("Total_Weight", "")}'
        pdf.set_x(x=self.col_facing)
        pdf.cell(w = self.col_middle_top, h = self.row_height, ln=False, align='L', text=line_text)
        line_text = f'Cost: {input_dict.get("Total_Cost", "")}'
        pdf.set_x(x=self.col_dp)
        pdf.cell(w = self.col_middle_top, h = self.row_height, ln=False, align='L', text=line_text)
        pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='C')

        line_text = f'Chassis: {input_dict.get("Chassis", "")}'
        pdf.set_x(x=self.col_middle_line)
        pdf.cell(w = self.col_middle_top, h = self.row_height, ln=False, align='L', text=line_text)
        line_text = f'Suspension: {input_dict.get("Suspension", "")}'
        pdf.set_x(x=self.col_facing)
        pdf.cell(w = self.col_middle_top, h = self.row_height, ln=False, align='L', text=line_text)
        line_text = f'HC: {input_dict.get("HC", "")}'
        pdf.set_x(x=self.col_dp)
        pdf.cell(w = self.col_middle_top, h = self.row_height, ln=False, align='L', text=line_text)
        pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='C')

        line_text = f'Accel: {input_dict.get("Accel", "")}'
        pdf.set_x(x=self.col_middle_line)
        pdf.cell(w = self.col_middle_top, h = self.row_height, ln=False, align='L', text=line_text)
        line_text = f'Top Speed: {input_dict.get("Top_Speed", "")}'
        pdf.set_x(x=self.col_facing)
        pdf.cell(w = self.col_middle_top, h = self.row_height, ln=False, align='L', text=line_text)
        pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='C')

        local_pf = str(input_dict.get("Total_Power_Factors", ""))
        local_mpg = str(input_dict.get("MPG", ""))
        print_me = local_mpg if local_mpg != "0" else local_pf
        line_text = f'Power/MPG: {print_me}'
        pdf.set_x(x=self.col_middle_line)
        pdf.cell(w = self.col_middle_top, h = self.row_height, ln=False, align='L', text=line_text)

        line_text = f'Range: {input_dict.get("Range", "")}'
        pdf.set_x(x=self.col_facing)
        pdf.cell(w = self.col_middle_top, h = self.row_height, ln=False, align='L', text=line_text)

        local_weight = int(self.to_float(input_dict.get("Total_Weight", "")))  # weight can be fractional, e.g. "340.80"
        local_dm: str = "1"
        if local_weight < 4000:
            local_dm = "2/3"
        elif local_weight > 7999:
            local_dm = 2
        line_text = f'DM: {local_dm}'
        pdf.set_x(x=self.col_dp)
        pdf.cell(w = self.col_middle_top, h = self.row_height, ln=False, align='L', text=line_text)
        pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='C')

    def draw_weapons(self, pdf: FPDF, input_dict: dict, start_row: int) -> int:
        pdf.set_xy(x=self.col_middle_line, y=self.row_y(start_row))
        """Given an FPDF object and an input_dict, draw the weapons section"""
        #Weapons details being printed
        pdf.set_x(x=self.col_middle_line)
        pdf.cell(w = self.width_weapon_name,   h = self.row_height, ln=False, align='L', text="Weapons")
        pdf.set_x(x=self.col_facing)
        pdf.cell(w = self.width_weapon_facing, h = self.row_height, ln=False, align='L', text="Facing")
        pdf.set_x(x=self.col_to_hit)
        pdf.cell(w = self.width_weapon_to_hit, h = self.row_height, ln=False, align='L', text="To Hit")
        pdf.set_x(x=self.col_damage)
        pdf.cell(w = self.width_weapon_damage, h = self.row_height, ln=False, align='L', text="Damage")
        pdf.set_x(x=self.col_ammo)
        pdf.cell(w = self.width_weapon_ammo,   h = self.row_height, ln=False, align='L', text="Ammo")
        pdf.set_x(x=self.col_weapon_dp)
        pdf.cell(w = self.width_weapon_dp,     h = self.row_height, ln=False, align='L', text="DP")
        pdf.cell(w = self.col_right_edge,      h = self.row_height, text="", ln=True, align='C') # Weapon Line Header

        for weapon_index in range(1, len(self.weapon_dropdown_string_vars) + 1):
            qty_index     = f"weapon_{weapon_index}_qty"
            name_index    = f"weapon_{weapon_index}_name"
            facing_index  = f"weapon_{weapon_index}_facing"
            to_hit_index  = f"weapon_{weapon_index}_to_hit"
            damage_index  = f"weapon_{weapon_index}_damage"
            ammo_index    = f"weapon_{weapon_index}_ammo"
            dp_index      = f"weapon_{weapon_index}_dp"
            weapon_qty    = input_dict.get(qty_index, "")
            weapon_name   = input_dict.get(name_index, "")
            weapon_facing = input_dict.get(facing_index, "")
            weapon_to_hit = input_dict.get(to_hit_index, "")
            weapon_damage = input_dict.get(damage_index, "")
            weapon_ammo   = input_dict.get(ammo_index, "")
            weapon_dp     = input_dict.get(dp_index, "")
            if weapon_name != "":
                pdf.set_x(x=self.col_middle_line)
                pdf.cell(w = self.width_weapon_name,  h = self.row_height, ln=False, align='L', text=f"{weapon_qty} {weapon_name}")
                pdf.set_x(x=self.col_facing)
                pdf.cell(w = self.width_weapon_facing, h = self.row_height, ln=False, align='L', text=f"{weapon_facing}")
                pdf.set_x(x=self.col_to_hit)
                pdf.cell(w = self.width_weapon_to_hit, h = self.row_height, ln=False, align='L', text=f"{weapon_to_hit}")
                pdf.set_x(x=self.col_damage)
                pdf.cell(w = self.width_weapon_damage, h = self.row_height, ln=False, align='L', text=f"{weapon_damage}")
                pdf.set_x(x=self.col_ammo)
                pdf.cell(w = self.width_weapon_ammo,   h = self.row_height, ln=False, align='L', text=f"{weapon_ammo}")
                pdf.set_x(x=self.col_weapon_dp)
                pdf.cell(w = self.width_weapon_dp,     h = self.row_height, ln=False, align='L', text=f"{weapon_dp}")
            pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='C') # Weapon Line Header
        return start_row + len(self.weapon_dropdown_string_vars)

    def draw_accessories(self, pdf: FPDF, input_dict: dict, start_row: int):
        pdf.set_xy(x=self.col_middle_line, y=self.row_y(start_row))
        """Given an FPDF object and an input_dict, draw the accessories section"""
        pdf.set_x(x=self.col_middle_line)
        pdf.cell(w = self.col_facing - self.col_middle_line, h = self.row_height, ln=True, align='L', text="Accessory")
        self.spoiler_airdam_count: int = 0
        self.ramplate_count: int = 0
        self.wheelhub_count_fl: int = 0
        self.wheelhub_count_fr: int = 0
        self.wheelhub_count_bl: int = 0
        self.wheelhub_count_br: int = 0
        self.wheelguard_count_fl: int = 0
        self.wheelguard_count_fr: int = 0
        self.wheelguard_count_bl: int = 0
        self.wheelguard_count_br: int = 0
        self.bumper_spike_count: int = 0
        # Which per-corner counter each wheel accessory adds to (matched against the start of the accessory name)
        wheel_counters = {
            "Wheelhubs, Front Left":    "wheelhub_count_fl",
            "Wheelhubs, Front Right":   "wheelhub_count_fr",
            "Wheelhubs, Rear Left":     "wheelhub_count_bl",
            "Wheelhubs, Rear Right":    "wheelhub_count_br",
            "Wheelguards, Front Left":  "wheelguard_count_fl",
            "Wheelguards, Front Right": "wheelguard_count_fr",
            "Wheelguards, Rear Left":   "wheelguard_count_bl",
            "Wheelguards, Rear Right":  "wheelguard_count_br",
        }

        def tally_and_print(acc_number: int, x_position: float):
            """Count one accessory toward the walkaround totals and print it at x_position."""
            accessory_qty    = input_dict.get(f"accessory_{acc_number}_qty", "")
            accessory_name   = input_dict.get(f"accessory_{acc_number}_name", "")
            accessory_qty_int: int = self.to_int(accessory_qty)
            if accessory_qty_int == 0 or accessory_name == "Accessory": # nothing meaningful selected (blank qty counts as 0)
                return
            if "Spoiler" in accessory_name:
                self.spoiler_airdam_count += accessory_qty_int
            elif "Ramplate" in accessory_name:
                self.ramplate_count += 1
            elif "Bumper Spikes" in accessory_name:
                self.bumper_spike_count += accessory_qty_int
            else:
                for prefix, counter in wheel_counters.items():
                    if accessory_name.startswith(prefix):
                        setattr(self, counter, getattr(self, counter) + accessory_qty_int)
                        break
            pdf.set_x(x=x_position)
            pdf.cell(w = self.col_facing - self.col_middle_line, h = self.row_height, ln=False, align='L', text=f"{accessory_qty} {accessory_name}")

        # Two accessories per printed line: odd-numbered entries in the left column, even-numbered in the right
        for acc_index in range(1, len(self.accessory_qty_string_vars) + 1, 2):
            tally_and_print(acc_index,     self.col_middle_line)
            tally_and_print(acc_index + 1, self.col_to_hit)
            pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='C')

        # Targeting computers and links: one full-width (wrapped) line each, after the accessories
        for line in self.accessory_extra_lines(pdf, input_dict):
            pdf.set_x(x=self.col_middle_line)
            pdf.cell(h = self.row_height, text=line, ln=True, align='L')
        pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='C')

    def accessory_extra_lines(self, pdf: FPDF, input_dict: dict) -> list:
        """Printed lines for the non-accessory equipment listed in the accessory box: targeting
        computers and links, already wrapped to the box width. make_pdf uses the count to size the box."""
        def clean(label: str) -> str:
            for prefix in ("Weapon: ", "Accessory: "):
                if label.startswith(prefix):
                    label = label[len(prefix):]
            return label.replace(" (Active)", "")

        texts: list = []
        for tc_index in range(1, len(self.tc_dropdown_string_vars) + 1):
            tc_qty = self.to_int(input_dict.get(f"tc_{tc_index}_qty", ""))
            tc_name = input_dict.get(f"tc_{tc_index}_name", "")
            if tc_qty == 0 or tc_name == "":
                continue
            details: list = []
            tc_weapon = input_dict.get(f"tc_{tc_index}_weapon", "(none)")
            tc_crew = input_dict.get(f"tc_{tc_index}_crew", "(none)")
            if tc_weapon not in ("", "(none)"):
                details.append(f"on {clean(tc_weapon)}")
            if tc_crew not in ("", "(none)"):
                details.append(tc_crew)
            texts.append(f"{tc_qty} {tc_name}" + (f" ({'; '.join(details)})" if details else ""))
        for link in input_dict.get("links", []):
            link_kind = "Smart Link" if link.get("smart") else "Link"
            texts.append(f"{link_kind} #{link['link_index']}: " + " + ".join(clean(item) for item in link["items"]))

        box_width = self.col_right_edge - self.col_middle_line + self.col_left_edge
        lines: list = []
        for text in texts:
            lines.extend(self.wrap_text(pdf, text, box_width))
        return lines

    def draw_speed(self, pdf: FPDF, input_dict: dict, start_row: int):
        """Given an FPDF object and an input_dict, draw the speed section"""
        # start_row may be further down than normally expected, and that's ok.
        # determine if self.row_speed_top or start_row is further down, and use that
        range_limit: int = 19
        input_row: int =  self.row_y(start_row)
        # self.row_speed_top
        # self.row_last
        if input_row < self.row_speed_top:
            input_row = self.row_speed_top

        # How many rows actually fit between here and the bottom of the usable page area?
        available_rows = int((self.row_last - input_row) / self.row_height)
        range_limit = max(available_rows, 0)

        if range_limit <= 0:
            return  # not enough room left on the page — skip the section entirely, including its header        

        pdf.set_xy(x=self.col_middle_line, y=input_row)
        pdf.rect(x=self.col_middle_line, y=input_row, w=self.col_right_edge-self.col_middle_line+self.col_left_edge, h=self.row_height, style="F") #Weapons header
        pdf.cell(w=self.col_middle_line, h=self.row_height, ln=True, align='L', text="Speed and Handling Record")
        for self.row_index in range(1, range_limit + 1):
            line_str: str = f"   {self.row_index:>2} _____  10   9   8   7   6   5   4  3   2   1   0   -1   -2   -3   -4   -5   -6"
            pdf.set_x(x=self.col_middle_line)
            pdf.cell(w = self.col_middle_line, h = self.row_height, ln=True, align='L', text=line_str)

    def draw_car_image(self, pdf: FPDF, input_dict: dict):
        """Given an FPDF object and an input_dict, draw the car image section"""
        #create car image here with checkboxes for damage
        #Draw rectangles
        cell_width = 2
        cell_height = 2
        pdf.set_draw_color(0, 0, 0) # Set border color (RGB)

        #Draw body
        x_value = self.col_left_edge + cell_width * 1
        y_value = self.row_5
        w_value = cell_width * 33
        h_value = cell_height * 23
        first_quarter_y = cell_height * 7
        mid_point_y     = cell_height * 11
        third_quarter_y = cell_height * 18
        first_quarter_x = cell_width * 10
        turret_x        = cell_width * 15
        mid_point_x     = cell_width * 16
        third_quarter_x = cell_width * 23
        pdf.rect(x = x_value, y = y_value, w = w_value, h = h_value, style = "D") #CWVRS line

        pdf.set_y(y=self.row_3)
        pdf.set_x(x=self.col_left_edge + mid_point_x - cell_width * 4)
        pdf.cell(w = 10, h = self.row_height, text="Front ===>>>>", ln=False, align='L')

        rear_tire_dp: int = int(input_dict.get("rear_tire_dp", "0"))
        front_tire_dp: int = int(input_dict.get("front_tire_dp", "0"))
        #Draw back left tire
        if rear_tire_dp > 0:
            self.draw_block(pdf,
                            x_start = self.col_left_edge + cell_width * 2,
                            y_start = y_value-cell_height,
                            block_count = rear_tire_dp,
                            print_down = False,
                            print_right = True,
                            forced_columns=0)
        #Draw front left tire
        if front_tire_dp > 0:
            self.draw_block(pdf,
                            x_start = self.col_left_edge + cell_width * 32,
                            y_start = y_value-cell_height,
                            block_count = front_tire_dp,
                            print_down = False,
                            print_right = False,
                            forced_columns=0)
        #Draw front right tire
        if front_tire_dp > 0:
            self.draw_block(pdf,
                            x_start = self.col_left_edge + cell_width * 32,
                            y_start = y_value + cell_height*23,
                            block_count = front_tire_dp,
                            print_down = True,
                            print_right = False,
                            forced_columns=0)
        #Draw back right tire
        if rear_tire_dp > 0:
            self.draw_block(pdf,
                            x_start = self.col_left_edge + cell_width * 2,
                            y_start = y_value + cell_height*23,
                            block_count = rear_tire_dp,
                            print_down = True,
                            print_right = True,
                            forced_columns=0)

        #Six wheel chassis: tires 5 and 6 are the second rear pair -- draw them one square to the right of the rear tires
        rear_tire_qty: int = self.to_int(input_dict.get("rear_tire_qty", "0"))
        if rear_tire_dp > 0 and rear_tire_qty >= 4:
            rear_block_rows: int = 2 if rear_tire_dp > 6 else 1                 # same sizing rule draw_block uses
            rear_block_width = cell_width * math.ceil(rear_tire_dp / rear_block_rows)
            second_rear_x = self.col_left_edge + cell_width * 2 + rear_block_width + cell_width
            #second back left tire
            self.draw_block(pdf,
                            x_start = second_rear_x,
                            y_start = y_value-cell_height,
                            block_count = rear_tire_dp,
                            print_down = False,
                            print_right = True,
                            forced_columns=0)
            #second back right tire
            self.draw_block(pdf,
                            x_start = second_rear_x,
                            y_start = y_value + cell_height*23,
                            block_count = rear_tire_dp,
                            print_down = True,
                            print_right = True,
                            forced_columns=0)

        #Scan the Accessories list for any wheeguards or hubs
        #Make the following presumptions:
        #1) wheelhubs at or under 20 are intended for the front wheels first
        #2) All values that are even are presumed to be evenly distributed
        #3) Without a very specific allocation of wheel hub and wheel guard armor, this will have to do
        wheel_armor_front_left_qty: int = 0
        wheel_armor_front_right_qty: int = 0
        wheel_armor_back_left_qty: int = 0
        wheel_armor_back_right_qty: int = 0
        wheel_armor_hub_front_left_qty: int = 0
        wheel_armor_hub_front_right_qty: int = 0
        wheel_armor_hub_back_left_qty: int = 0
        wheel_armor_hub_back_right_qty: int = 0
        for wheel_armor_index in range (1,31):
            qty_index    = f"accessory_{wheel_armor_index}_qty"
            qty_str = input_dict.get(qty_index, "0")
            qty = self.to_int(qty_str)  # blank, spaces or junk count as 0
            if qty > 0: #not every entry will have a count
                name_index   = f"accessory_{wheel_armor_index}_name"
                name = input_dict.get(name_index, "")
                if 'Wheelguards, Front Left' in name:
                    wheel_armor_front_left_qty += qty
                if 'Wheelguards, Front Right' in name:
                    wheel_armor_front_right_qty += qty
                elif 'Wheelguards, Rear Left' in name:
                    wheel_armor_back_left_qty += qty
                elif 'Wheelguards, Rear Right' in name:
                    wheel_armor_back_right_qty += qty
                elif 'Wheelhubs, Front Left' in name:
                    wheel_armor_hub_front_left_qty += qty
                elif 'Wheelhubs, Front Right' in name:
                    wheel_armor_hub_front_right_qty += qty
                elif 'Wheelhubs, Rear Left' in name:
                    wheel_armor_hub_back_left_qty += qty
                elif 'Wheelhubs, Rear Right' in name:
                    wheel_armor_hub_back_right_qty += qty
        # back right
        self.draw_block(pdf, x_start = self.col_left_edge + cell_width,
                                     y_start = y_value + cell_height * 25,
                                     block_count = wheel_armor_hub_back_right_qty,
                                     print_down = True,
                                     print_right = True,
                                     forced_columns = 1)
        # back left
        self.draw_block(pdf, x_start = self.col_left_edge + cell_width,
                                     y_start = y_value-cell_height * 3,
                                     block_count = wheel_armor_hub_back_left_qty,
                                     print_down = False,
                                     print_right = True,
                                     forced_columns = 1)
        #front right
        self.draw_block(pdf, x_start = self.col_left_edge + cell_width * 33,
                                     y_start = y_value + cell_height * 25,
                                     block_count = wheel_armor_hub_front_right_qty,
                                     print_down = True,
                                     print_right = False,
                                     forced_columns = 1)
        #front left
        self.draw_block(pdf, x_start = self.col_left_edge + cell_width * 33,
                                     y_start = y_value-cell_height * 3,
                                     block_count = wheel_armor_hub_front_left_qty,
                                     print_down = False,
                                     print_right = False,
                                     forced_columns = 1)
        #front right
        self.draw_block(pdf, x_start = self.col_left_edge + cell_width * 33,
                                     y_start = y_value + cell_height * 25,
                                     block_count = wheel_armor_hub_front_right_qty,
                                     print_down = True,
                                     print_right = False,
                                     forced_columns = 1)
        #front left
        self.draw_block(pdf, x_start = self.col_left_edge + cell_width * 33,
                                     y_start = y_value-cell_height * 3,
                                     block_count = wheel_armor_hub_front_left_qty,
                                     print_down = False,
                                     print_right = False,
                                     forced_columns = 1)
        # back right
        self.draw_block(pdf, x_start = self.col_left_edge + cell_width,
                                 y_start = y_value + cell_height * 26,
                                 block_count = wheel_armor_back_right_qty,
                                 print_down = True,
                                 print_right = True,
                                 forced_columns = 1)
        # back left
        self.draw_block(pdf, x_start = self.col_left_edge + cell_width,
                            y_start = y_value-cell_height * 4,
                            block_count = wheel_armor_back_left_qty,
                            print_down = False,
                            print_right = True,
                            forced_columns = 1)
        #front right
        self.draw_block(pdf, x_start = self.col_left_edge + cell_width * 33,
                                 y_start = y_value + cell_height * 26,
                                 block_count = wheel_armor_front_right_qty,
                                 print_down = True,
                                 print_right = False,
                                 forced_columns = 1)
        #front left
        self.draw_block(pdf, x_start = self.col_left_edge + cell_width * 33,
                            y_start = y_value-cell_height * 4,
                            block_count = wheel_armor_front_left_qty,
                            print_down = False,
                            print_right = False,
                            forced_columns = 1)

        #Weapons list
        front_list:  list = []
        right_list:  list = []
        left_list:   list = []
        back_list:   list = []
        top_list:    list = []
        bottom_list: list = []
        driver_list: list = []
        gunner_list: list = []
        d_g_list:    list = []
        engine_list: list = []
        tank_list:   list = []

        #draw the optional component armor sections, based on which component it is protecting
        for row_index in range(1,len(self.ca_dropdown_string_vars) + 1):
            dp_index     = f"ca_{row_index}_dp"
            ca_dp        = self.to_int(input_dict.get(dp_index, ""))  # blank count = 0
            if ca_dp != 0: #skip one if the dp is zero
                facing_index = f"ca_{row_index}_facing"
                type_index   = f"ca_{row_index}_type"
                ca_facing    = input_dict.get(facing_index, "")
                if ca_facing == "Front":
                    front_list.append(("CA", ca_dp))
                elif ca_facing == "Back":
                    back_list.append(("CA", ca_dp))
                elif ca_facing == "Left":
                    left_list.append(("CA", ca_dp))
                elif ca_facing == "Right":
                    right_list.append(("CA", ca_dp))
                elif ca_facing == "Top":
                    top_list.append(("CA", ca_dp))
                elif ca_facing == "Underbody":
                    bottom_list.append(("CA", ca_dp))
                elif ca_facing == "Driver":
                    driver_list.append(("CA", ca_dp))
                elif ca_facing == "Gunner":
                    gunner_list.append(("CA", ca_dp))
                elif ca_facing == "Driver & Gunner":
                    d_g_list.append(("CA", ca_dp))
                elif ca_facing == "Power Plant":
                    engine_list.append(("CA", ca_dp))
                elif ca_facing == "Gas Tank":
                    tank_list.append(("CA", ca_dp))
        for weapon_index in range (1, self.weapon_rows_count + 1):
            qty_index    = f"weapon_{weapon_index}_qty"
            qty_str = input_dict.get(qty_index, "0")
            qty = self.to_int(qty_str)  # blank, spaces or junk count as 0
            if qty > 0: #not every entry will have a count
                name_index   = f"weapon_{weapon_index}_abbv" # the short name is printed beside the weapon's boxes
                facing_index = f"weapon_{weapon_index}_facing"
                dp_index     = f"weapon_{weapon_index}_dp"
                name = input_dict.get(name_index, "")
                facing = input_dict.get(facing_index, "")
                dp_str = input_dict.get(dp_index, "0")
                if dp_str == "":
                    dp = 0
                else:
                    dp = int(dp_str)
                if facing == "Top":
                    for _ in range(0,qty):
                        top_list.append((name, dp))
                if facing == "Front":
                    for _ in range(0,qty):
                        front_list.append((name, dp))
                if facing == "Back":
                    for _ in range(0,qty):
                        back_list.append((name, dp))
                if facing == "Right":
                    for _ in range(0,qty):
                        right_list.append((name, dp))
                if facing == "Left":
                    for _ in range(0,qty):
                        left_list.append((name, dp))
                if facing == "Underbody":
                    for _ in range(0,qty):
                        bottom_list.append((name, dp))
        #rocket boosters share their facing's edge with the weapons there (1 DP per space)
        rb_facing_lists = {"Front": front_list, "Back": back_list,
                           "Left": left_list, "Right": right_list,
                           "Top": top_list, "Underbody": bottom_list}
        for rb_index in range(1, len(self.rb_pounds_qty_string_vars) + 1):
            rb_dp = self.to_int(input_dict.get(f"rb_{rb_index}_dp", ""))
            rb_list = rb_facing_lists.get(input_dict.get(f"rb_{rb_index}_facing", ""))
            if rb_dp > 0 and rb_list is not None: # skip unbuilt rows and an unchosen facing
                rb_list.append(("RB", rb_dp))
        #iterate thru the lists and display the cells based on how many weapons there are on a facing
        if len(front_list) > 0:
            x_start = x_value + w_value - cell_width
            y_start = y_value + mid_point_y - ((len(front_list) - 1) * cell_height * 2)/2
            self.draw_weapon_facing(pdf=pdf, input_list = front_list, facing = "front", x_start = x_start, y_start = y_start, print_down = True, print_right = False, increment_x = False)
        if len(back_list) > 0:
            x_start = x_value
            y_start = y_value + mid_point_y - ((len(back_list) - 1) * cell_height * 2)/2
            self.draw_weapon_facing(pdf=pdf, input_list = back_list, facing = "back", x_start = x_start, y_start = y_start, print_down = True, print_right = True, increment_x = False)
        if len(right_list) > 0:
            x_start = self.col_left_edge + mid_point_x - ((len(right_list) - 1) * cell_width * 2)/2
            y_start = y_value + h_value - cell_height
            self.draw_weapon_facing(pdf=pdf, input_list = right_list,  facing = "right",x_start = x_start, y_start = y_start, print_down = False, print_right = True, increment_x = True)
        if len(left_list) > 0:
            x_start = self.col_left_edge + mid_point_x - ((len(left_list) - 1) * cell_width * 2)/2
            y_start = y_value
            self.draw_weapon_facing(pdf=pdf, input_list = left_list, facing = "left", x_start = x_start, y_start = y_start, print_down = True, print_right = True, increment_x = True)
        if len(top_list) > 0:
            x_start = self.col_left_edge + turret_x
            y_start = y_value + mid_point_y - ((len(top_list) - 1) * cell_height * 2)/2
            self.draw_weapon_facing(pdf = pdf, input_list = top_list,
                            facing = "top",
                            x_start = x_start,
                            y_start = y_start,
                            print_down = True,
                            print_right = False,
                            increment_x = False)
        if len(bottom_list) > 0:
            x_start = self.col_left_edge + turret_x
            y_start = y_value + third_quarter_y - ((len(bottom_list) - 1) * cell_height * 2)/2
            self.draw_weapon_facing(pdf = pdf, input_list = bottom_list,
                            facing = "bottom",
                            x_start = x_start,
                            y_start = y_start,
                            print_down = True,
                            print_right = False,
                            increment_x = False)

        #draw engine and optional gas tank
        engine_dp_str = input_dict.get("Engine_DP", "0")
        engine_dp = int(engine_dp_str)
        if engine_dp > 0:
            pdf.set_y(y=y_value + first_quarter_y - cell_height)
            pdf.set_x(x=self.col_left_edge + third_quarter_x)
            pdf.cell(w = 10, h = self.row_height, text="PP", ln=False, align='L')
        if len(engine_list) > 0:
            for _, entry_dp in engine_list:
                engine_dp += int(entry_dp) # Add the component armor to the engine (this might go slightly wrong with metal)
        divider: int = math.ceil(engine_dp/8)
        if divider == 0:
            divider = 1
        self.draw_block(pdf,
                            x_start = self.col_left_edge + third_quarter_x,
                            y_start = y_value + first_quarter_y + cell_height,
                            block_count = engine_dp,
                            print_down = True,
                            print_right = True,
                            forced_columns=math.ceil(engine_dp/divider))

        gas_tank_dp = self.to_int(self.label_hidden_gas_tank_dp.cget("text"))
        if len(tank_list) > 0:
            for _, entry_dp in tank_list:
                gas_tank_dp += int(entry_dp) # Add the component armor to the gas tank (this might go slightly wrong with metal)
        if gas_tank_dp > 0:
            pdf.set_y(y=y_value + first_quarter_y - cell_height)
            pdf.set_x(x=self.col_left_edge + first_quarter_x-cell_width*2)
            pdf.cell(w = 10, h = self.row_height, text="GT", ln=False, align='L')
            self.draw_block(pdf,
                            x_start = self.col_left_edge + first_quarter_x,
                            y_start = y_value + first_quarter_y + cell_height,
                            block_count = gas_tank_dp,
                            print_down = True,
                            print_right = False,
                            forced_columns=int(gas_tank_dp/3))

        #draw driver and optional gunner
        crew_count: int = int(input_dict.get("driver_gunner", 0))
        pass_count: int = int(input_dict.get("passenger", 0))
        driver_dp: int = 3
        gunner_dp: int = 3

        body_armor_list: list = []
        for pe_index in range (1,11):
            qty_index  = f"pe_qty_{pe_index}"
            qty_value  = int(input_dict.get(qty_index, "0"))
            if qty_value > 0:
                name_index = f"pe_name_{pe_index}"
                name_str   = input_dict.get(name_index, "")
                if name_str in ['Body Armor', "Body Armor, Blended", "Body Armor, Improved", "Body Armor, Improved, Blended", "Impact Armor", "Spiked Armor"]:
                    if name_str in ["Body Armor, Improved", "Body Armor, Improved, Blended", "Impact Armor", "Spiked Armor"]:
                        for qty_index in range(0, qty_value):
                            body_armor_list.append((name_str, qty_value, 6))
                    else:
                        for qty_index in range(0, qty_value):
                            body_armor_list.append((name_str, qty_value, 3))

        if len(body_armor_list) > 0:
            name_str, qty_value, ba_dp = body_armor_list[0]
            driver_dp += ba_dp
        if len(driver_list) > 0:
            for _, entry_dp in driver_list:
                driver_dp += int(entry_dp) # Add the component armor to the driver (this might go slightly wrong with metal)
        if len(body_armor_list) > 1:
            name_str, qty_value, ba_dp = body_armor_list[1]
            gunner_dp += ba_dp
        if len(gunner_list) > 0:
            for _, entry_dp in gunner_list:
                gunner_dp += int(entry_dp) # Add the component armor to the driver (this might go slightly wrong with metal)

        if crew_count > 0:
            pdf.set_y(y=y_value + first_quarter_y - cell_height)
            pdf.set_x(x=self.col_left_edge + mid_point_x + cell_width * 3)
            pdf.cell(w = 10, h = self.row_height, text="DR", ln=False, align='L')
            self.draw_block(pdf,
                            x_start = self.col_left_edge + third_quarter_x - cell_width * 2,
                            y_start = y_value + mid_point_y,
                            block_count = driver_dp, #expand for body armor and component armor
                            print_down = False,
                            print_right = False,
                            forced_columns=4)
        if crew_count > 1:
            pdf.set_y(y= y_value + mid_point_y + cell_height)
            pdf.set_x(x=self.col_left_edge + mid_point_x + cell_width * 3)
            pdf.cell(w = 10, h = self.row_height, text="GR", ln=False, align='L')
            self.draw_block(pdf,
                            x_start = self.col_left_edge + third_quarter_x - cell_width * 2,
                            y_start = y_value + mid_point_y + cell_height * 3,
                            block_count = gunner_dp, #expand for body armor and component armor
                            print_down = True,
                            print_right = False,
                            forced_columns=4)
        d_g_dp: int = 0
        if len(d_g_list) > 0:
            for _, entry_dp in d_g_list:
                d_g_dp += int(entry_dp) # Add the component armor to the driver (this might go slightly wrong with metal)
        if d_g_dp > 0:
            self.draw_block(pdf,
                            x_start = self.col_left_edge + mid_point_x + cell_width * 2,
                            y_start = y_value + mid_point_y - cell_height * 5,
                            block_count = d_g_dp, #expand for body armor and component armor
                            print_down = True,
                            print_right = False,
                            forced_columns=d_g_dp)

    def draw_weapon_facing(self, pdf: FPDF,
                            input_list: list,
                            facing: str,
                            x_start: int,
                            y_start: int,
                            print_down: bool,
                            print_right: bool,
                            increment_x: bool):
        """given the existing parameters, draw the blocks necessary"""
        ca_found: bool = False
        cell_width = 2
        cell_height = 2
        local_x_start = x_start
        local_y_start = y_start
        x_adjustment = 0
        y_adjustment = 0
        if facing == "front":
            x_adjustment = (-1) * cell_width
        elif facing in ["top", "bottom"]:
            x_adjustment = (-1) * cell_width # force CA to be two columns for space savings
        elif facing == "back":
            x_adjustment = cell_width
        elif facing == "left":
            y_adjustment = cell_height
        elif facing == "right":
            y_adjustment = (-1) * cell_height

        # along the left and right edges the weapons sit only two cells apart, so when any label there is
        # wider than that, every other label drops one line further from the edge to keep them from touching
        widest_label = max((self.label_width(pdf, name) for name, _ in input_list if name and name != "CA"), default=0)
        stagger_labels = facing in ["left", "right"] and widest_label > cell_width * 2 - 0.5
        label_count = 0

        for local_name, local_dp in input_list:
            local_x_start = x_start
            local_y_start = y_start
            forced_columns = 0
            if not ca_found:
                ca_found = local_name == "CA" #only set this once, if ever
                if ca_found:
                    if facing in ["front", "back", "top", "bottom"]: # the local_y_start is adjusted for centering the number of weapons vertically
                        local_y_start = self.row_5 + cell_height * (16 - local_dp)
                        forced_columns = local_dp
                    elif facing in ["left", "right"]:
                        local_x_start = self.col_left_edge + cell_width * (16 - local_dp/2)
                        forced_columns = 1
                else:
                    if facing in ["front", "back"]: # the local_y_start is adjusted for centering the number of weapons vertically
                        forced_columns = 0
                    elif facing in ["top", "bottom"]:
                        forced_columns = 0
                    elif facing in ["left", "right"]:
                        forced_columns = local_dp

            else: #This is for the weapon adjustments after the CA has printed, or if there is no CA at all
                if facing in ["front", "back"]:
                    local_x_start = x_start + x_adjustment
                if facing in ["top", "bottom"]:
                    local_x_start = x_start + x_adjustment
                    forced_columns = 2 # try to make the weapons squared up for space savings
                elif facing in ["left", "right"]:
                    local_y_start = y_start + y_adjustment
                    forced_columns = local_dp

            block_columns, block_rows = self.draw_block(pdf,
                        x_start = local_x_start,
                        y_start = local_y_start,
                        block_count = local_dp,
                        print_down = print_down,
                        print_right = print_right,
                        forced_columns = forced_columns)
            if local_name != "CA":
                if local_name and block_columns > 0:
                    self.draw_facing_label(pdf, text = local_name, facing = facing,
                                           x_start = local_x_start, y_start = local_y_start,
                                           block_columns = block_columns, block_rows = block_rows,
                                           print_down = print_down, print_right = print_right,
                                           line_offset = label_count % 2 if stagger_labels else 0)
                    label_count += 1
                if increment_x:
                    x_start += cell_width * 2
                else:
                    y_start += cell_height * 2
                    if facing in ["top", "bottom"]:
                        y_start += cell_height

    def label_width(self, pdf: FPDF, text: str) -> float:
        """Width of text in the small type draw_facing_label prints in, leaving the pdf's font as it was."""
        saved_font = (pdf.font_family, pdf.font_style, pdf.font_size_pt)
        pdf.set_font("Helvetica", size=5)
        width = pdf.get_string_width(text)
        pdf.set_font(saved_font[0], saved_font[1], saved_font[2])
        return width

    def draw_facing_label(self, pdf: FPDF, text: str, facing: str, x_start: float, y_start: float,
                          block_columns: int, block_rows: int, print_down: bool, print_right: bool,
                          line_offset: int = 0):
        """Print a weapon's short name (Abbv) in small type beside the block draw_block just drew.
           All labels read level with the page. Front, back, top and underbody labels sit beside the block,
           toward the open middle of the drawing; left and right labels sit centred under or over it, inside
           the car, line_offset lines further in (for staggering crowded edges)."""
        cell_width = 2
        cell_height = 2
        gap = 0.5
        # the block's footprint, the same way draw_block lays it out from its starting corner
        x_left   = x_start if print_right else x_start - (block_columns - 1) * cell_width
        x_right  = x_left + block_columns * cell_width
        y_top    = y_start if print_down else y_start - (block_rows - 1) * cell_height
        y_bottom = y_top + block_rows * cell_height
        x_middle = (x_left + x_right) / 2
        y_middle = (y_top + y_bottom) / 2

        saved_font = (pdf.font_family, pdf.font_style, pdf.font_size_pt)
        pdf.set_font("Helvetica", size=5)
        half_cap = pdf.font_size * 0.36 # half the height of a capital, to centre the text on the block
        line_height = pdf.font_size * 1.1
        text_width = pdf.get_string_width(text)
        if facing in ["front", "top", "bottom"]: # to the left of the block (to the right of a turret is the crew)
            pdf.text(x = x_left - gap - text_width, y = y_middle + half_cap, text = text)
        elif facing == "left": # along the top edge of the drawing: centred below the block
            pdf.text(x = x_middle - text_width / 2, y = y_bottom + gap + half_cap * 2 + line_offset * line_height, text = text)
        elif facing == "right": # along the bottom edge of the drawing: centred above the block
            pdf.text(x = x_middle - text_width / 2, y = y_top - gap - line_offset * line_height, text = text)
        else: # back: to the right of the block, inside the car
            pdf.text(x = x_right + gap, y = y_middle + half_cap, text = text)
        pdf.set_font(saved_font[0], saved_font[1], saved_font[2])

    def draw_block(self, pdf: FPDF, x_start: int, y_start: int, block_count: int, print_down: bool, print_right: bool, forced_columns: int):
        """Given a pdf, starting coordinates and block_count, create a rectangle of identical squares,
           adjust to make the smalles footprint possible"""
        if block_count <= 0: #nothing to print here
            return 0, 0
        cell_width = 2
        cell_height = 2
        row_max = 1
        cell_count = 0
        if block_count > 6: #large number
            row_max = 2
        if forced_columns > 0:
            row_max = forced_columns
        column_count = math.ceil(block_count/row_max)
        if print_down and print_right:
            for row_index in range(0, row_max): #range treats the upper limit as "less than", not "less than or equal to"
                for col_index in range(0, math.ceil(block_count/row_max)): #row_max should never be zero
                    x_value = x_start + (cell_width * col_index)
                    y_value = y_start + (cell_height * row_index)
                    if cell_count < block_count:
                        pdf.rect(x = x_value, y = y_value, w=cell_width, h=cell_height, style="D") #CWVRS line
                    cell_count += 1
        elif print_down and not print_right:
            for row_index in range(0, row_max): #range treats the upper limit as "less than", not "less than or equal to"
                for col_index in reversed(range(0, math.ceil(block_count/row_max))): #row_max should never be zero
                    x_value = x_start - (cell_width * col_index)
                    y_value = y_start + (cell_height * row_index)
                    if cell_count < block_count:
                        pdf.rect(x = x_value, y = y_value, w=cell_width, h=cell_height, style="D") #CWVRS line
                    cell_count += 1
        elif not print_down and print_right:
            for row_index in reversed(range(0, row_max)): #range treats the upper limit as "less than", not "less than or equal to"
                for col_index in range(0, math.ceil(block_count/row_max)): #row_max should never be zero
                    x_value = x_start + (cell_width * col_index)
                    y_value = y_start - (cell_height * row_index)
                    if cell_count < block_count:
                        pdf.rect(x = x_value, y = y_value, w=cell_width, h=cell_height, style="D") #CWVRS line
                    cell_count += 1
        elif not print_down and not print_right:
            for row_index in reversed(range(0, row_max)): #range treats the upper limit as "less than", not "less than or equal to"
                for col_index in reversed(range(0, math.ceil(block_count/row_max))): #row_max should never be zero
                    x_value = x_start - (cell_width * col_index)
                    y_value = y_start - (cell_height * row_index)
                    if cell_count < block_count:
                        pdf.rect(x = x_value, y = y_value, w=cell_width, h=cell_height, style="D") #CWVRS line
                    cell_count += 1
        return column_count, row_max # the footprint, in cells, for anyone placing a label beside it
    
    def draw_ca(self, pdf: FPDF, input_dict: dict, start_row: int):
        """Caller must ensure row_count > 0 before calling this."""
        pdf.set_xy(x=self.col_left_edge, y=self.row_y(start_row))
        pdf.cell(w=self.col_middle_line, h=self.row_height, ln=False, align='L', text="Component Armor:")
        pdf.set_x(x=self.col_ca_type)
        pdf.cell(w=self.col_middle_line, h=self.row_height, ln=False, align='L', text="Type:")
        pdf.set_x(x=self.col_ca_dp)
        pdf.cell(w=self.col_middle_line, h=self.row_height, ln=True, align='L', text="DP:")
        for row_index in range(1, len(self.ca_dropdown_string_vars) + 1):
            facing_index = f"ca_{row_index}_facing"
            type_index   = f"ca_{row_index}_type"
            dp_index     = f"ca_{row_index}_dp"
            ca_facing    = input_dict.get(facing_index, "")
            ca_type      = input_dict.get(type_index, "").replace(" Component Armor", "")
            ca_dp        = input_dict.get(dp_index, "")
            if ca_dp != '0':
                pdf.set_x(x=self.col_left_edge)
                pdf.cell(w=self.col_right_edge, h=self.row_height, ln=False, align='L', text=ca_facing)
                pdf.set_x(x=self.col_ca_type)
                pdf.cell(w=self.col_right_edge, h=self.row_height, ln=False, align='L', text=ca_type)
                pdf.set_x(x=self.col_ca_dp)
                pdf.cell(w=self.col_right_edge, h=self.row_height, ln=False, align='L', text=ca_dp)
            pdf.cell(w=self.col_right_edge, h=self.row_height, text="", ln=True, align='C')

    def draw_engine(self, pdf: FPDF, input_dict: dict, start_row: int)-> int:
        """Always exactly 1 header + 1 data row, fixed height."""
        pdf.set_xy(x=self.col_left_edge, y=self.row_y(start_row))
        pdf.rect(x=self.col_left_edge, y=self.row_y(start_row), w=self.col_middle_line-self.col_left_edge, h=self.row_height,    style="F") #engine and tank header
        pdf.rect(x=self.col_left_edge, y=self.row_y(start_row), w=self.col_middle_line-self.col_left_edge, h=self.row_height,    style="D") #engine and tank

        pdf.cell(w=self.col_middle_line, h=self.row_height, ln=True, align='L', text="Engine and Tank DP:")
        pdf.set_x(x=self.col_left_edge)
        pdf.cell(w=self.col_right_edge, h=self.row_height, text=input_dict.get("Engine_Type", ""), ln=False, align='L')
        pdf.set_x(x=self.col_engine_dp)
        pdf.cell(w=self.col_right_edge, h=self.row_height, text=input_dict.get("Engine_DP", ""), ln=False, align='L')
        if input_dict.get("GasQty", "") != "":
            pdf.set_x(x=self.col_engine_tank)
            pdf.cell(w=self.col_right_edge, h=self.row_height, text=input_dict.get("GasTank", "").replace(" Gas Tank", ""), ln=False, align='L')
            pdf.set_x(x=self.col_engine_tkdp)
            pdf.cell(w=self.col_right_edge, h=self.row_height, text=input_dict.get("GasDp", ""), ln=False, align='L')
        pdf.cell(w=self.col_right_edge, h=self.row_height, text="", ln=True, align='C')
        return start_row + 3

    def draw_tires(self, pdf: FPDF, input_dict: dict, start_row: int)-> int:
        """Only draws rows that actually have data — 0, 1, or 2 lines."""
        pdf.set_xy(x=self.col_left_edge, y=self.row_y(start_row))
        pdf.rect(x=self.col_left_edge, y=self.row_y(start_row), w=self.col_middle_line-self.col_left_edge, h=self.row_height,    style="F") #tires header
        pdf.rect(x=self.col_left_edge, y=self.row_y(start_row + 1), w=self.col_middle_line-self.col_left_edge, h=self.row_height*2,  style="D") #tires

        pdf.cell(w=self.col_middle_line, h=self.row_height, ln=True, align='L', text="Tires:")
    
        local_front_tire_qty  = str(input_dict.get("front_tire_qty", ""))
        local_front_tire_name = str(input_dict.get("front_tire", ""))
        local_front_tire_dp   = str(input_dict.get("front_tire_dp", ""))
        local_rear_tire_qty   = str(input_dict.get("rear_tire_qty", ""))
        local_rear_tire_name  = str(input_dict.get("rear_tire", ""))
        local_rear_tire_dp    = str(input_dict.get("rear_tire_dp", ""))
    
        if local_front_tire_qty != "":
            pdf.set_x(x=self.col_left_edge)
            pdf.cell(h=self.row_height, text=local_front_tire_qty, ln=False, align='L')
            pdf.set_x(x=self.col_ca_type)
            pdf.cell(h=self.row_height, text=local_front_tire_name, ln=False, align='L')
            pdf.set_x(x=self.col_ca_dp)
            pdf.cell(h=self.row_height, text=local_front_tire_dp, ln=False, align='L')
            pdf.cell(w=self.col_right_edge, h=self.row_height, text="", ln=True, align='C')
    
        if local_rear_tire_qty != "":
            pdf.set_x(x=self.col_left_edge)
            pdf.cell(h=self.row_height, text=local_rear_tire_qty, ln=False, align='L')
            pdf.set_x(x=self.col_ca_type)
            pdf.cell(h=self.row_height, text=local_rear_tire_name, ln=False, align='L')
            pdf.set_x(x=self.col_ca_dp)
            pdf.cell(h=self.row_height, text=local_rear_tire_dp, ln=False, align='L')
            pdf.cell(w=self.col_right_edge, h=self.row_height, text="", ln=True, align='C')
        return start_row + 3

    def draw_armor(self, pdf: FPDF, input_dict: dict, start_row: int)-> int:
        """Given an FPDF object and an input_dict, draw the Notes section"""
        pdf.set_xy(x=self.col_left_edge, y=self.row_y(start_row))
        pdf.rect(x=self.col_left_edge, y=self.row_y(start_row), w=self.col_middle_line-self.col_left_edge, h=self.row_height,    style="F") #armor header
        pdf.rect(x=self.col_left_edge, y=self.row_y(start_row), w=self.col_middle_line-self.col_left_edge, h=self.row_height*8,  style="D") #armor
        pdf.cell(w=self.col_middle_line, h = self.row_height, ln=True, align='L', text="Armor:")

        def armor_qty(key: str) -> str:
            """A blank (or missing) allocation box means zero points -- treat it exactly like "0"."""
            return str(input_dict.get(key, "")).strip() or "0"

        local_outer_front_qty  = armor_qty("armor_outer_front_qty")
        local_inner_front_qty  = armor_qty("armor_inner_front_qty")
        local_outer_back_qty   = armor_qty("armor_outer_back_qty")
        local_inner_back_qty   = armor_qty("armor_inner_back_qty")
        local_outer_left_qty   = armor_qty("armor_outer_left_qty")
        local_inner_left_qty   = armor_qty("armor_inner_left_qty")
        local_outer_right_qty  = armor_qty("armor_outer_right_qty")
        local_inner_right_qty  = armor_qty("armor_inner_right_qty")
        local_outer_top_qty    = armor_qty("armor_outer_top_qty")
        local_inner_top_qty    = armor_qty("armor_inner_top_qty")
        local_outer_bottom_qty = armor_qty("armor_outer_bottom_qty")
        local_inner_bottom_qty = armor_qty("armor_inner_bottom_qty")

        any_outer: bool = local_outer_front_qty  != "0" or \
                          local_outer_back_qty   != "0" or \
                          local_outer_left_qty   != "0" or \
                          local_outer_right_qty  != "0" or \
                          local_outer_top_qty    != "0" or \
                          local_outer_bottom_qty != "0"
        any_inner: bool = local_inner_front_qty  != "0" or \
                          local_inner_back_qty   != "0" or \
                          local_inner_left_qty   != "0" or \
                          local_inner_right_qty  != "0" or \
                          local_inner_top_qty    != "0" or \
                          local_inner_bottom_qty != "0"

        if any_outer:
            local_outer_armor_name = input_dict.get("Outer_Armor_Name", "").replace(" Outer Armor", "")
            pdf.set_x(x=self.col_left_armor)
            pdf.cell(h = self.row_height, text=local_outer_armor_name, ln=False, align='L')
        if any_inner:
            local_inner_armor_name = input_dict.get("Inner_Armor_Name","").replace(" Inner Armor", "")
            pdf.set_x(x=self.col_middle_armor)
            pdf.cell(h = self.row_height, text=local_inner_armor_name, ln=False, align='L')
        pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='C')

        pdf.set_x(x=self.col_left_edge)
        pdf.cell(h = self.row_height, text="Front", ln=False, align='L')
        if local_outer_front_qty  != "0":
            pdf.set_x(x=self.col_left_armor)
            pdf.cell(h = self.row_height, text=local_outer_front_qty, ln=False, align='L')
        if local_inner_front_qty  != "0":
            pdf.set_x(x=self.col_middle_armor)
            pdf.cell(h = self.row_height, text=local_inner_front_qty, ln=False, align='L')
        pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='C')

        pdf.set_x(x=self.col_left_edge)
        pdf.cell(h = self.row_height, text="Back", ln=False, align='L')
        if local_outer_back_qty   != "0":
            pdf.set_x(x=self.col_left_armor)
            pdf.cell(h = self.row_height, text=local_outer_back_qty, ln=False, align='L')
        if local_inner_back_qty   != "0":
            pdf.set_x(x=self.col_middle_armor)
            pdf.cell(h = self.row_height, text=local_inner_back_qty, ln=False, align='L')
        pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='C')

        pdf.set_x(x=self.col_left_edge)
        pdf.cell(h = self.row_height, text="Left", ln=False, align='L')
        if local_outer_left_qty   != "0":
            pdf.set_x(x=self.col_left_armor)
            pdf.cell(h = self.row_height, text=local_outer_left_qty, ln=False, align='L')
        if local_inner_left_qty   != "0":
            pdf.set_x(x=self.col_middle_armor)
            pdf.cell(h = self.row_height, text=local_inner_left_qty, ln=False, align='L')
        pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='C')

        pdf.set_x(x=self.col_left_edge)
        pdf.cell(h = self.row_height, text="Right", ln=False, align='L')
        if local_outer_right_qty  != "0":
            pdf.set_x(x=self.col_left_armor)
            pdf.cell(h = self.row_height, text=local_outer_right_qty, ln=False, align='L')
        if local_inner_right_qty  != "0":
            pdf.set_x(x=self.col_middle_armor)
            pdf.cell(h = self.row_height, text=local_inner_right_qty, ln=False, align='L')
        pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='C')

        pdf.set_x(x=self.col_left_edge)
        pdf.cell(h = self.row_height, text="Top", ln=False, align='L')
        if local_outer_top_qty    != "0":
            pdf.set_x(x=self.col_left_armor)
            pdf.cell(h = self.row_height, text=local_outer_top_qty, ln=False, align='L')
        if local_inner_top_qty    != "0":
            pdf.set_x(x=self.col_middle_armor)
            pdf.cell(h = self.row_height, text=local_inner_top_qty, ln=False, align='L')
        pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='C')

        pdf.set_x(x=self.col_left_edge)
        pdf.cell(h = self.row_height, text="Bottom", ln=False, align='L')
        if local_outer_bottom_qty != "0":
            pdf.set_x(x=self.col_left_armor)
            pdf.cell(h = self.row_height, text=local_outer_bottom_qty, ln=False, align='L')
        if local_inner_bottom_qty != "0":
            pdf.set_x(x=self.col_middle_armor)
            pdf.cell(h = self.row_height, text=local_inner_bottom_qty, ln=False, align='L')
        pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='C')
        return start_row + 8
        
    def format_speed_quarter(self, value: float) -> str:
        """Rounds to the nearest 0.25 and formats: whole numbers show no decimal,
        quarter-steps show exactly two decimal places (e.g. 56.75, 63.00 -> 63)."""
        rounded = round(value * 4) / 4
        if rounded == int(rounded):
            return str(int(rounded))
        return f"{rounded:.2f}"

    def draw_notes(self, pdf: FPDF, input_dict: dict, start_row: int) -> int:
        """Given an FPDF object and an input_dict, draw the Notes section"""
        pdf.set_xy(x=self.col_left_edge, y=self.row_y(start_row))
        pdf.rect(x=self.col_left_edge, y=self.row_y(start_row), w=self.col_middle_line-self.col_left_edge, h=self.row_height,    style="F") #Walkaround header
        pdf.cell(w = self.col_middle_line, h = self.row_height, ln=False, align='L', text="Notes:")
        pdf.cell(w = self.col_right_edge, h = self.row_height, text="", ln=True, align='L')
        
        has_spoiler_airdam = False
        has_htm            = False
        has_hdhtm          = False
        has_overdrive      = False
        output_text: str   = ""
        total_spoiler_airdam_qty: int = 0
        
        acc_index = 1
        while f"accessory_{acc_index}_name" in input_dict:
            acc_name = input_dict.get(f"accessory_{acc_index}_name", "")
            acc_qty = input_dict.get(f"accessory_{acc_index}_qty", "0")
        
            if acc_qty != "0" and acc_name != "Accessory":
                if "Spoiler" in acc_name or "Airdam" in acc_name:
                    total_spoiler_airdam_qty += self.to_int(acc_qty, default=0)
                elif "HDHTM" in acc_name or "Heavy Duty" in acc_name:
                    has_hdhtm = True
                elif "HTM" in acc_name:
                    has_htm = True
                elif "Overdrive" in acc_name:
                    has_overdrive = True
        
            acc_index += 1
        has_spoiler_airdam = total_spoiler_airdam_qty >= 2

        # Notes contents HC with spoiler and airdam, if it is there
        if has_spoiler_airdam:
            output_text = f"HC w/Spoiler or Airdam: {int(float(input_dict.get('HC', '0'))) + 1}"
        else:
            output_text = ""
        pdf.set_x(x=self.col_left_edge)            
        pdf.cell(w = self.col_middle_line, h = self.row_height, text=output_text, ln=True, align='L')
        # top speed with HTMS, if it's purchased
        if has_htm:
            speed_val = self.to_int(input_dict.get('Top_Speed', '0')) * 0.75            
            output_text = f"Top Speed w/ HTMs: {self.format_speed_quarter(speed_val)}"
        else:
            output_text = ""
        pdf.set_x(x=self.col_left_edge)            
        pdf.cell(w = self.col_middle_line, h = self.row_height, text=output_text, ln=True, align='L')
        # top speed with HDHTMs, if it's purchased
        if has_hdhtm:
            speed_val = self.to_int(input_dict.get('Top_Speed', '0')) * 2 / 3
            output_text = f"Top Speed w/ HDHTMs: {self.format_speed_quarter(speed_val)}"
        else:
            output_text = ""
        pdf.set_x(x=self.col_left_edge)            
        pdf.cell(w = self.col_middle_line, h = self.row_height, text=output_text, ln=True, align='L')
        # top speed with overdrive, if it's purchased
        if has_overdrive:
            speed_val = self.to_int(input_dict.get('Top_Speed', '0')) + 20
            output_text = f"Top Speed w/ Overdrive: {self.format_speed_quarter(speed_val)}"
        else:
            output_text = ""
        pdf.set_x(x=self.col_left_edge)            
        pdf.cell(w = self.col_middle_line, h = self.row_height, text=output_text, ln=True, align='L')
        return start_row + 5

    def wrap_text(self, pdf: FPDF, text: str, width: float) -> list:
        """Split text into lines that each fit within width (in the pdf's current font),
        breaking between words. Always returns at least one line."""
        usable_width = width - 2 * pdf.c_margin  # cell() pads the text by c_margin on each side
        lines: list = []
        current = ""
        for word in text.split(" "):
            candidate = word if current == "" else f"{current} {word}"
            if current != "" and pdf.get_string_width(candidate) > usable_width:
                lines.append(current)  # this word doesn't fit -- it starts the next line
                current = word
            else:
                current = candidate
        lines.append(current)
        return lines

    def print_wrapped_line(self, pdf: FPDF, text: str, x: float, width: float) -> int:
        """Print text starting at x, dropping to the next line between words whenever the text
        would run past x + width. Returns the number of printed lines (at least 1)."""
        lines = self.wrap_text(pdf, text, width)
        for line in lines:
            pdf.set_x(x)
            pdf.cell(h = self.row_height, text=line if line.strip() else " ", ln=True, align='L')
        return len(lines)

    def draw_walkarounds(self, pdf: FPDF, input_dict: dict, start_row: int) -> int:
        """Given an FPDF object and an input_dict, draw the WalkAround section"""
        return_row: int = 0
        self.walkaround_width = self.col_middle_line - self.col_left_edge  # text wraps at the section's right border
        pdf.set_xy(x=self.col_left_edge, y=self.row_y(start_row))
        walkaround_top_y = self.row_y(start_row + 1)
        available_rows = int((self.row_last - walkaround_top_y) / self.row_height)
        available_rows = max(available_rows, 0)
        pdf.rect(x=self.col_left_edge, y=self.row_y(start_row), w=self.col_middle_line-self.col_left_edge, h=self.row_height,    style="F") #Walkaround header
        pdf.cell(w=self.col_middle_line, h = self.row_height, ln=True, align='L', text="Walkaround:")
        return_row = return_row + 1

        #Walkaround Line 1
        crew_count: int = int(input_dict.get("driver_gunner", 0))
        pass_count: int = int(input_dict.get("passenger", 0))
        tire_count: int = int(input_dict.get("front_tire_qty", 0)) + int(input_dict.get("rear_tire_qty", 0))
        line_text: str = f'{input_dict.get("Body", "")}, {input_dict.get("Engine_Type", "")} Engine, Crew: {crew_count}'
        return_row = return_row + self.print_wrapped_line(pdf, line_text, self.col_left_edge, self.walkaround_width)

        #Walkaround Line 2
        pass_text: str = ""
        tire_text: str = f'Tire Count: {tire_count}'
        if pass_count > 0: #this is rare
            pass_text = f'Pass: {pass_count} '
        line_text: str = f'{pass_text}{tire_text}'
        return_row = return_row + self.print_wrapped_line(pdf, line_text, self.col_left_edge, self.walkaround_width)

        #Walkaround Line 3
        spoiler_airdam_text: str = ""
        ramplate_text: str = ""
        wheelhub_text: str = ""
        wheelguard_text: str = ""
        bumper_spike_text: str = ""
        if self.spoiler_airdam_count > 0:
            spoiler_airdam_text = f'Spoiler/airdam: {self.spoiler_airdam_count} '
        if self.ramplate_count > 0:
            ramplate_text = f'Ramplate: {self.ramplate_count} '

        wheelhub_text = f"Wheelhubs: {sides}" if (sides := ", ".join(label for label, count in [
            ("front left",  self.wheelhub_count_fl),
            ("front right", self.wheelhub_count_fr),
            ("back left",   self.wheelhub_count_bl),
            ("back right",  self.wheelhub_count_br),
        ] if count > 0)) else ""

        wheelguard_text = f"Wheel guards: {sides}" if (sides := ", ".join(label for label, count in [
            ("front left",  self.wheelguard_count_fl),
            ("front right", self.wheelguard_count_fr),
            ("back left",   self.wheelguard_count_bl),
            ("back right",  self.wheelguard_count_br),
        ] if count > 0)) else ""

        if self.bumper_spike_count > 0:
            bumper_spike_text = f'Bumper spikes: {self.bumper_spike_count} '
        line_text: str = f'{spoiler_airdam_text}{ramplate_text}'
        return_row = return_row + self.print_wrapped_line(pdf, line_text if line_text else " ", self.col_left_edge, self.walkaround_width)
        # One line each for wheelhubs / wheel guards / bumper spikes -- with all four corners listed,
        # two of them together are too wide for the walkaround column. Still one blank line if none.
        wheel_lines: list = [part.strip() for part in (wheelhub_text, wheelguard_text, bumper_spike_text) if part]
        for line_text in (wheel_lines or [" "]):
            return_row = return_row + self.print_wrapped_line(pdf, line_text, self.col_left_edge, self.walkaround_width)

        # Weapons section of WalkAround
        local_weapon_list: list = [] #CRL
        for weapon_index in range (1, len(self.weapon_dropdown_string_vars) + 1):
            type_index:   str = str(f'weapon_type_{weapon_index}')
            facing_index: str = str(f'weapon_{weapon_index}_facing')
            qty_index:    str = str(f'weapon_{weapon_index}_qty')
            type_entry:   str = input_dict.get(type_index, "").title()
            facing_entry: str = input_dict.get(facing_index, "")
            qty_entry:    str = input_dict.get(qty_index, "")
            if type_entry != 'Weapon':
                local_weapon_list.append((qty_entry, type_entry, facing_entry))
        if len(local_weapon_list) > 0: #some designs may have no vehicular weapons, and that's ok
            for local_entry in local_weapon_list:
                line_text = f'{local_entry[0]} {local_entry[1]} {local_entry[2]}'
                return_row = return_row + self.print_wrapped_line(pdf, line_text, self.col_left_edge, self.walkaround_width)
        
        for pe_index in range(1,len(self.pe_dropdown_string_vars) + 1):
            name_index: str = str(f'pe_name_{pe_index}')
            qty_index: str  = str(f'pe_qty_{pe_index}')
            name_entry: str = input_dict.get(name_index, "")
            qty_entry: str  = input_dict.get(qty_index, "")
            if name_entry != "" and qty_entry != "" and qty_entry != 0:
                line_text = f'{qty_entry} {name_entry}'
                return_row = return_row + self.print_wrapped_line(pdf, line_text, self.col_left_edge, self.walkaround_width)
        return start_row + return_row

    def end_pdf(self, pdf: FPDF, output_name: str):
        """Given an FPDF object and an output name, finish the file and display it"""
        # Output the PDF to a file
        pdf.output(output_name)
        if os.path.exists(output_name):
            webbrowser.open(output_name)
        print("PDF generated successfully as fpdf_example.pdf")
    
    def scan_available_firing_actions(self, include_links=False) -> list:
        """Scans dynamic weapon and accessory rows to find all valid link targets.
        Returns a list of dicts: {"id": <stable id string>, "label": <display text>, "type": <category>}
        """
        actions = []
    
        linkable_accessory_names = ["Fire Extinguisher (FE)", 
         "High Torque Motors (HTM)",
        "HTMs, Heavy Duty (HDHTM)", 
        "Improved FE (IFE)", 
        "External Weapons Pod Ejector", 
        "Nitrous Oxide", 
        "Overdrive", 
        "Radio Detonator - sender", 
        "Retractable Wheelguards", 
        "Weapon Concealment", 
        "Weapon Concealment - 3+ space weapons",
        "Weapon Timer", 
        "Ejection Seat",
        "Ejection Seat - no chute or glider", 
        "Jettison Joinings"]

        for idx in range(len(self.weapon_row_ids)):
            row_id = self.weapon_row_ids[idx]
    
            # Use the SPECIFIC weapon selection, not the category dropdown
            if idx >= len(self.sub_weapon_dropdown_string_vars):
                continue
            name = self.sub_weapon_dropdown_string_vars[idx].get()
            if not name or name in ["Select Weapon", "No items available", "None"]:
                continue
    
            facing = "Facing"
            if idx < len(self.weapon_mount_dropdown_string_vars):
                try:
                    facing = self.weapon_mount_dropdown_string_vars[idx].get()
                except (AttributeError, tk.TclError):
                    facing = "Facing"
    
            qty = self.to_int(self.weapon_qty_string_vars[idx].get(), default=0)
    
            for unit_num in range(1, qty + 1):
                action_id = f"weapon-{row_id}-{unit_num}"
                if qty > 1:
                    label = f"Weapon: {name} ({unit_num} of {qty}) ({facing})"
                else:
                    label = f"Weapon: {name} ({facing})"
                actions.append({"id": action_id, "label": label, "type": "weapon"})
    
        for idx in range(len(self.accessory_row_ids)):
            row_id = self.accessory_row_ids[idx]
            name = self.accessory_dropdown_string_vars[idx].get()
            if name not in linkable_accessory_names:
                continue
    
            action_id = f"accessory-{row_id}"
            label = f"Accessory: {name}"
            actions.append({"id": action_id, "label": label, "type": "accessory"})
    
        if include_links:
            for i in range(self.link_rows_count):
                if hasattr(self, 'link_selections') and self.link_selections[i]:
                    actions.append({"id": f"link-{i}", "label": f"Link #{i+1} (Active)", "type": "link"})
    
        return actions

    def open_link_selector(self, event, row_index):
        """Opens a pop-up checklist window to select multiple actions for a link row."""
        available_actions = self.scan_available_firing_actions()
        if len(available_actions) == 0:
            return
    
        popup = tk.Toplevel()
        popup.title(f"Configure Link #{row_index + 1}")
        popup.geometry(f"+{event.x_root}+{event.y_root}")
        popup.grab_set()
    
        frame = tk.Frame(popup)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
    
        canvas = tk.Canvas(frame)
        scrollbar = tk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas)
    
        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
    
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
        # Keyed by action ID now, not the raw action itself
        chk_vars: dict = {}
        current_selections = self.link_selections[row_index]  # list of ids
    
        def save_and_close():
            chosen_ids = [action_id for action_id, var in chk_vars.items() if var.get()]
            self.link_selections[row_index] = chosen_ids
    
            if chosen_ids:
                # Look up labels for display, in case the entry field should show human-readable text
                id_to_label = {a["id"]: a["label"] for a in available_actions}
                display_labels = [id_to_label.get(aid, aid) for aid in chosen_ids]
                self.link_entry_vars[row_index].set(", ".join(display_labels))
            else:
                self.link_entry_vars[row_index].set("Click Here to Create Link")
    
            self.recalculate()
            popup.destroy()
    
        for action in available_actions:
            action_id = action["id"]
            action_label = action["label"]
            var = tk.BooleanVar(value=(action_id in current_selections))
            chk_vars[action_id] = var
            cb = tk.Checkbutton(scroll_frame, text=action_label, variable=var, anchor="w")
            cb.pack(fill="x", anchor="w", pady=2)
    
        btn_save = tk.Button(popup, text="Apply Link", command=save_and_close, bg="lightgreen")
        btn_save.pack(fill="x", padx=10, pady=(0, 10))

    def open_bt_selector(self, event, row_index):
        """Opens a pop-up checklist window to select multiple actions for a Bumper Trigger row."""
        # Notice the True parameter passed to include active links in the selection checklist
        available_actions = self.scan_available_firing_actions(include_links=True)

        popup = tk.Toplevel()
        popup.title(f"Configure Bumper Trigger #{row_index + 1}")
        popup.geometry(f"+{event.x_root}+{event.y_root}")
        popup.grab_set()

        frame = tk.Frame(popup)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
    
        canvas = tk.Canvas(frame)
        scrollbar = tk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas)
    
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        chk_vars = {}
        current_selections = self.bt_selections[row_index]

        def save_and_close():
            chosen = [act for act, var in chk_vars.items() if var.get() and act != "None"]
            self.bt_selections[row_index] = chosen
        
            if chosen:
                id_to_label = {a["id"]: a["label"] for a in available_actions}
                display_labels = [id_to_label.get(cid, cid) for cid in chosen]
                self.bt_entry_vars[row_index].set(", ".join(display_labels))
            else:
                self.bt_entry_vars[row_index].set("Click Here to Create Bumper Trigger")
        
            self.recalculate()
            popup.destroy()
    
        for action in available_actions:
            action_id = action["id"]
            action_label = action["label"]
            var = tk.BooleanVar(value=(action_id in current_selections))
            chk_vars[action_id] = var
            cb = tk.Checkbutton(scroll_frame, text=action_label, variable=var, anchor="w")
            cb.pack(fill="x", anchor="w", pady=2)


        btn_save = tk.Button(popup, text="Apply Bumper Trigger", command=save_and_close, bg="lightgreen")
        btn_save.pack(fill="x", padx=10, pady=(0, 10))

    def _on_mouse_wheel_unified(self, event):
        """
        A single, cross-platform callback that processes mouse wheel movements
        and scrolls the master canvas vertically.
        """
        # 1. Windows and macOS pass the scroll distance via event.delta
        if event.delta:
            # Shift the canvas view based on rotation direction
            self.my_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            
        # 2. Linux passes scroll inputs via discrete event buttons (Button 4/5)
        else:
            if event.num == 4: # Scroll Up
                self.my_canvas.yview_scroll(-1, "units")
            elif event.num == 5: # Scroll Down
                self.my_canvas.yview_scroll(1, "units")

    def get_crew_skill_point_cost(self, level: int) -> int:
        """Point cost for a single skill at the given level. ASSUMPTION
        (flagged, not yet confirmed): cost = level + 1, so level 0
        ("average", the minimum to function) costs 1 point -- matching
        what was described. See my chat message for the concrete
        implication this has (all three skills at level 0 already spends
        the full 3-point budget) -- change this in one place if the real
        formula differs.
        """
        return max(0, level) + 1
 
    def on_select_crew_unified(self, row_number: int):
        """Fires when a crew row's Title dropdown or any of its three
        skill fields change. Updates weight/spaces from Title, and
        triggers a full recalculate."""
        idx = row_number
 
        title = self.crew_dropdown_string_vars[idx].get()
        if title == "Passenger":
            weight, spaces = 150, 1
        else:  # Driver or Gunner
            weight, spaces = 150, 2
 
        self.crew_weight_label_objects[idx].configure(text=str(weight))
        self.crew_spaces_label_objects[idx].configure(text=str(spaces))
 
        self.recalculate()
 
    def on_button_crew_skill_qty_unified(self, row_number: int, skill_name: str, direction: str):
        """Increments/decrements one of a crew row's three skill levels,
        enforcing the 3-point-per-crew-member budget (see
        get_crew_skill_point_cost)."""
        idx = row_number
 
        skill_vars = {
            "driver":     self.crew_driver_skill_string_vars,
            "gunner":     self.crew_gunner_skill_string_vars,
            "handgunner": self.crew_handgunner_skill_string_vars,
        }
        this_var = skill_vars[skill_name][idx]
        current_val = self.to_int(this_var.get(), default=0)
 
        if direction == "down":
            new_val = max(0, current_val - 1)
            this_var.set(str(new_val))
            return
 
        # direction == "up": only allow if the resulting total point
        # spend for THIS crew member stays within the 3-point budget.
        other_levels = [
            self.to_int(v[idx].get(), default=0)
            for name, v in skill_vars.items() if name != skill_name
        ]
        prospective_total = self.get_crew_skill_point_cost(current_val + 1) + sum(
            self.get_crew_skill_point_cost(lvl) for lvl in other_levels
        )
        if prospective_total > 4:
            return  # over budget -- refuse the increment
 
        this_var.set(str(current_val + 1))

    def delete_crew_row(self, row_index: int):
        """Deletes the crew row at 0-based row_index, rebuilding the
        Crew section from surviving data."""
        surviving_rows = []
        for i in range(len(self.crew_dropdown_string_vars)):
            if i == row_index:
                continue
            surviving_rows.append({
                "title":      self.crew_dropdown_string_vars[i].get(),
                "driver":     self.crew_driver_skill_string_vars[i].get(),
                "gunner":     self.crew_gunner_skill_string_vars[i].get(),
                "handgunner": self.crew_handgunner_skill_string_vars[i].get(),
            })
 
        if hasattr(self, 'crew_container_frame') and self.crew_container_frame is not None:
            self.crew_container_frame.grid_forget()
            self.crew_container_frame.destroy()
 
        self.crew_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.crew_container_frame.grid(row=self.crew_row, column=0, columnspan=30, sticky="nsew")
 
        self.next_crew_id = 1
        self.crew_row_ids = []

        self.crew_dropdown_string_vars = []
        self.crew_dropdown_objects = []
        self.crew_driver_skill_string_vars = []
        self.crew_driver_skill_entry_objects = []
        self.crew_driver_skill_up_button_objects = []
        self.crew_driver_skill_down_button_objects = []
        self.crew_gunner_skill_string_vars = []
        self.crew_gunner_skill_entry_objects = []
        self.crew_gunner_skill_up_button_objects = []
        self.crew_gunner_skill_down_button_objects = []
        self.crew_handgunner_skill_string_vars = []
        self.crew_handgunner_skill_entry_objects = []
        self.crew_handgunner_skill_up_button_objects = []
        self.crew_handgunner_skill_down_button_objects = []
        self.crew_weight_label_objects = []
        self.crew_spaces_label_objects = []
        self.crew_delete_button_objects = []
        self.crew_rows_count = 0
 
        self.is_loading = True
        for row_data in surviving_rows:
            self.add_new_crew_row()
            idx = len(self.crew_dropdown_string_vars) - 1
            self.crew_dropdown_string_vars[idx].set(row_data["title"])
            self.crew_driver_skill_string_vars[idx].set(row_data["driver"])
            self.crew_gunner_skill_string_vars[idx].set(row_data["gunner"])
            self.crew_handgunner_skill_string_vars[idx].set(row_data["handgunner"])
        self.is_loading = False
 
        for idx in range(len(self.crew_dropdown_string_vars)):
            self.on_select_crew_unified(row_number=idx)
 
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
        self.recalculate()

    def add_new_crew_row_header(self):
        """Add the header row for the Crew section (runs once, on the first crew row)."""
        column_track_vars = [
            self.grid_col_item, self.grid_col_qty, self.grid_left_up_button, self.grid_left_down_button,
            self.grid_col_weapon_ammo_entry, self.grid_col_weapon_ammo_qty_up, self.grid_col_weapon_ammo_qty_down,
            self.grid_col_extra_mag_entry, self.grid_col_extra_mag_qty_up, self.grid_col_extra_mag_qty_down,
            self.grid_col_weight, self.grid_col_spaces,
        ]
        for c_idx in column_track_vars:
            global_width = self.second_frame.columnconfigure(c_idx, "minsize")
            self.crew_container_frame.columnconfigure(c_idx, minsize=global_width)
 
        headers_matrix = [
            ("Crew Title", 1, self.grid_col_item),
            ("Driver",     3, self.grid_col_qty),
            ("Gunner",     3, self.grid_col_weapon_ammo_entry),
            ("HandGunner", 3, self.grid_col_extra_mag_entry),
            ("Weight",     1, self.grid_col_weight),
            ("Spaces",     1, self.grid_col_spaces),
        ]
        for text, span, col_idx in headers_matrix:
            lbl = tk.Label(self.crew_container_frame, text=text, anchor="w")
            lbl.grid(row=1, column=col_idx, sticky="w", columnspan=span)
 
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
 
    def add_new_crew_row(self):
        """Add a new dynamic Crew row. Bound to the '+ Add Crew Row' button.
 
        Each crew member gets a Title (Driver/Gunner/Passenger) and three
        skill levels (Driver, Gunner, HandGunner), each starting at level 0
        ("average", the minimum to function). ASSUMPTION: the 3-point skill
        budget is PER CREW MEMBER (each row has its own independent 3
        points to allocate), not a fleet-wide pool shared across all crew
        -- flag if that's wrong, since it changes on_button_crew_skill_qty_unified's
        validation scope.
        """
        if len(self.crew_dropdown_string_vars) == 0:
            self.add_new_crew_row_header()
 
        row_idx = len(self.crew_dropdown_string_vars) + 2  # row 0 = Add button, row 1 = header, data starts at 2
        row_number_for_this_row = len(self.crew_dropdown_string_vars)
 
        self.crew_row_ids.append(self.next_crew_id)
        self.next_crew_id += 1
 
        up_arrow = "\u2191"
        down_arrow = "\u2193"
 
        # Title dropdown: Driver / Gunner / Passenger
        title_var = tk.StringVar(value="Driver")
        self.crew_dropdown_string_vars.append(title_var)
        title_dropdown = ttk.OptionMenu(
            self.crew_container_frame, title_var, "Driver", "Driver", "Gunner", "Passenger"
        )
        title_dropdown.grid(column=self.grid_col_item, row=row_idx, sticky="w")
        self.crew_dropdown_objects.append(title_dropdown)
 
        title_var.trace_add(
            "write", lambda *args, r=row_number_for_this_row: self.on_select_crew_unified(row_number=r)
        )
 
        # Driver skill -- entry + spinners
        driver_var = tk.StringVar(value="0")
        self.crew_driver_skill_string_vars.append(driver_var)
        driver_entry = ttk.Entry(self.crew_container_frame, textvariable=driver_var, width=3, justify="center")
        driver_entry.grid(column=self.grid_col_qty, row=row_idx, sticky="w")
        self.crew_driver_skill_entry_objects.append(driver_entry)
 
        driver_up = tk.Button(
            self.crew_container_frame, text=up_arrow,
            command=lambda r=row_number_for_this_row: self.on_button_crew_skill_qty_unified(r, "driver", direction="up")
        )
        driver_up.grid(column=self.grid_left_up_button, row=row_idx, sticky="nsew")
        self.crew_driver_skill_up_button_objects.append(driver_up)
 
        driver_dn = tk.Button(
            self.crew_container_frame, text=down_arrow,
            command=lambda r=row_number_for_this_row: self.on_button_crew_skill_qty_unified(r, "driver", direction="down")
        )
        driver_dn.grid(column=self.grid_left_down_button, row=row_idx, sticky="nsew")
        self.crew_driver_skill_down_button_objects.append(driver_dn)
 
        driver_var.trace_add(
            "write", lambda *args, r=row_number_for_this_row: self.on_select_crew_unified(row_number=r)
        )
 
        # Gunner skill -- entry + spinners (reuses the ammo-qty column triple)
        gunner_var = tk.StringVar(value="0")
        self.crew_gunner_skill_string_vars.append(gunner_var)
        gunner_entry = ttk.Entry(self.crew_container_frame, textvariable=gunner_var, width=3, justify="center")
        gunner_entry.grid(column=self.grid_col_weapon_ammo_entry, row=row_idx, sticky="w")
        self.crew_gunner_skill_entry_objects.append(gunner_entry)
 
        gunner_up = tk.Button(
            self.crew_container_frame, text=up_arrow,
            command=lambda r=row_number_for_this_row: self.on_button_crew_skill_qty_unified(r, "gunner", direction="up")
        )
        gunner_up.grid(column=self.grid_col_weapon_ammo_qty_up, row=row_idx, sticky="nsew")
        self.crew_gunner_skill_up_button_objects.append(gunner_up)
 
        gunner_dn = tk.Button(
            self.crew_container_frame, text=down_arrow,
            command=lambda r=row_number_for_this_row: self.on_button_crew_skill_qty_unified(r, "gunner", direction="down")
        )
        gunner_dn.grid(column=self.grid_col_weapon_ammo_qty_down, row=row_idx, sticky="nsew")
        self.crew_gunner_skill_down_button_objects.append(gunner_dn)
 
        gunner_var.trace_add(
            "write", lambda *args, r=row_number_for_this_row: self.on_select_crew_unified(row_number=r)
        )
 
        # HandGunner skill -- entry + spinners (reuses the extra-mags column triple)
        handgunner_var = tk.StringVar(value="0")
        self.crew_handgunner_skill_string_vars.append(handgunner_var)
        handgunner_entry = ttk.Entry(self.crew_container_frame, textvariable=handgunner_var, width=3, justify="center")
        handgunner_entry.grid(column=self.grid_col_extra_mag_entry, row=row_idx, sticky="w")
        self.crew_handgunner_skill_entry_objects.append(handgunner_entry)
 
        handgunner_up = tk.Button(
            self.crew_container_frame, text=up_arrow,
            command=lambda r=row_number_for_this_row: self.on_button_crew_skill_qty_unified(r, "handgunner", direction="up")
        )
        handgunner_up.grid(column=self.grid_col_extra_mag_qty_up, row=row_idx, sticky="nsew")
        self.crew_handgunner_skill_up_button_objects.append(handgunner_up)
 
        handgunner_dn = tk.Button(
            self.crew_container_frame, text=down_arrow,
            command=lambda r=row_number_for_this_row: self.on_button_crew_skill_qty_unified(r, "handgunner", direction="down")
        )
        handgunner_dn.grid(column=self.grid_col_extra_mag_qty_down, row=row_idx, sticky="nsew")
        self.crew_handgunner_skill_down_button_objects.append(handgunner_dn)
 
        handgunner_var.trace_add(
            "write", lambda *args, r=row_number_for_this_row: self.on_select_crew_unified(row_number=r)
        )
 
        # Weight / Spaces -- computed from Title, not directly editable
        lbl_weight = tk.Label(self.crew_container_frame, text="150", width=8, anchor="w")
        lbl_weight.grid(column=self.grid_col_weight, row=row_idx, sticky="w")
        self.crew_weight_label_objects.append(lbl_weight)
 
        lbl_spaces = tk.Label(self.crew_container_frame, text="2", width=8, anchor="w")
        lbl_spaces.grid(column=self.grid_col_spaces, row=row_idx, sticky="w")
        self.crew_spaces_label_objects.append(lbl_spaces)
 
        del_btn = self.add_delete_button(
            self.crew_container_frame, reference_widget=title_dropdown,
            command=lambda r=row_number_for_this_row: self.delete_crew_row(r)
        )
        self.crew_delete_button_objects.append(del_btn)
 
        self.crew_rows_count += 1
 
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
 
        self.on_select_crew_unified(row_number=row_number_for_this_row)

    def delete_weapon_row(self, row_index: int):
        """Deletes the weapon row at 0-based row_index, rebuilding the Weapons section from surviving data."""
    
        # 1. Capture surviving rows' source-of-truth data (skip the deleted index).
        #    Cost/weight/spaces/to-hit/damage/dp are NOT captured — they're derived
        #    and will be recomputed correctly once each row is replayed.
        surviving_rows = []
        for i in range(len(self.weapon_dropdown_string_vars)):
            if i == row_index:
                continue
            surviving_rows.append({
                "category":   self.weapon_dropdown_string_vars[i].get(),
                "weapon":     self.sub_weapon_dropdown_string_vars[i].get() if i < len(self.sub_weapon_dropdown_string_vars) else "",
                "qty":        self.weapon_qty_string_vars[i].get(),
                "ammo":       self.weapon_ammo_qty_string_vars[i].get(),
                "extra_mags": self.weapon_extra_mag_qty_string_vars[i].get(),
                "facing":     self.weapon_mount_dropdown_string_vars[i].get(),
            })
    
        # 2. Destroy the entire section and rebuild it empty — same pattern as menu_file_new.
        if hasattr(self, 'weapon_container_frame') and self.weapon_container_frame is not None:
            self.weapon_container_frame.grid_forget()
            self.weapon_container_frame.destroy()
    
        self.weapon_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.weapon_container_frame.grid(row=self.weapon_row, column=0, columnspan=30, sticky="nsew")
    
        self.weapon_rows_count = 0
        self.next_weapon_id = 1
        self.weapon_row_ids = []
        self.weapon_dropdown_string_vars = []
        self.weapon_dropdown_objects = []
        self.weapon_qty_string_vars = []
        self.weapon_qty_entry_objects = []
        self.weapon_qty_up_button_objects = []
        self.weapon_qty_down_button_objects = []
        self.weapon_ammo_qty_string_vars = []
        self.weapon_ammo_qty_entry_objects = []
        self.weapon_ammo_qty_up_button_objects = []
        self.weapon_ammo_qty_down_button_objects = []
        self.weapon_extra_mag_qty_string_vars = []
        self.weapon_extra_mag_qty_entry_objects = []
        self.weapon_extra_mag_qty_up_button_objects = []
        self.weapon_extra_mag_qty_down_button_objects = []
        self.weapon_cost_label_objects = []
        self.weapon_weight_label_objects = []
        self.weapon_spaces_label_objects = []
        self.weapon_mount_dropdown_string_vars = []
        self.weapon_mount_dropdown_objects = []
        self.weapon_to_hit_label_objects = []
        self.weapon_damage_label_objects = []
        self.weapon_dp_label_objects = []
        self.weapon_delete_button_objects = []
        self.sub_weapon_dropdown_string_vars = []
        self.sub_weapon_dropdown_objects = []
    
        self.add_weapon_btn = tk.Button(
            self.weapon_container_frame, text="➕ Add Weapon Row",
            command=self.add_new_weapon_row_tactical, bg="#e1f5fe"
        )
        self.add_weapon_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)
    
        # 3. Replay each surviving row, mirroring load_record's exact sequencing —
        #    suppress recalculation while restoring values, then recalc once at the end.
        self.is_loading = True
        for row_data in surviving_rows:
            self.add_new_weapon_row_tactical()
            idx = self.weapon_rows_count  # 1-based index of the row just created
    
            self.on_weapon_category_changed(
                selected_category=row_data["category"],
                row_number=idx,
                cluster_frame=self.weapon_container_frame
            )
            self.weapon_dropdown_string_vars[idx - 1].set(row_data["category"])
            self.sub_weapon_dropdown_string_vars[idx - 1].set(row_data["weapon"])
            self.weapon_qty_string_vars[idx - 1].set(row_data["qty"])
            self.weapon_ammo_qty_string_vars[idx - 1].set(row_data["ammo"])
            self.weapon_extra_mag_qty_string_vars[idx - 1].set(row_data["extra_mags"])
            self.weapon_mount_dropdown_string_vars[idx - 1].set(row_data["facing"])
        self.is_loading = False
    
        # 4. Now that every row's data is restored, recalculate each one for real —
        #    matches the fixed row_number+1 pattern from the load_record bug fix.
        for idx in range(1, self.weapon_rows_count + 1):
            self.on_select_sub_weapon_unified(row_number=idx)
    
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
        self.recalculate()

    def add_new_weapon_row_tactical(self):

        self.weapon_row_ids.append(self.next_weapon_id)
        self.next_weapon_id += 1

        # 1. FORCE THE INTERNAL WEAPON FRAME TO INNER-LOCK COLUMNS 
        column_track_vars = [
            self.grid_col_item, self.grid_col_qty, self.grid_left_up_button,
            self.grid_left_down_button, self.grid_col_weapon_ammo_entry,
            self.grid_col_extra_mag_entry, self.grid_col_dp, self.grid_col_power_factors,
            self.grid_col_base_mpg, self.grid_col_cost, self.grid_col_weight,
            self.grid_col_spaces, self.grid_col_last_column
        ]
        for c_idx in column_track_vars:
            global_width = self.second_frame.columnconfigure(c_idx, "minsize")
            self.weapon_container_frame.columnconfigure(c_idx, minsize=global_width)

        # 2. TEMPLATE HEADERS GENERATION (RUNS ONLY ON ENTRY 1 AT THE TOP)
        if self.weapon_rows_count == 0:
            headers_matrix = [ #columnspan
                ("Weapon",      1, self.grid_col_item),
                ("Qty",         1, self.grid_col_qty),
                ("Ammo Qty",    3, self.grid_col_weapon_ammo_entry),
                ("Extra Mags",  3, self.grid_col_extra_mag_entry),
                ("Cost",        1, self.grid_col_cost),
                ("Weight",      1, self.grid_col_weight),
                ("Spaces",      1, self.grid_col_spaces),
                ("Facing",      1, self.grid_col_dp),
                ("To Hit",      1, self.grid_col_power_factors),
                ("Damage",      1, self.grid_col_base_mpg),
                ("DP",          1, self.grid_col_test_track), 
            ]
            for text, span, col_idx in headers_matrix:
                lbl = tk.Label(self.weapon_container_frame, text=text, anchor="w")
                lbl.grid(row=1, column=col_idx, sticky="w", columnspan=span)

        # Update counter tracking loops
        self.weapon_rows_count += 1
        idx = self.weapon_rows_count

        # Each cluster spans exactly 2 structured row levels
        row_top = 2 + ((idx - 1) * 2)
        row_bottom = row_top + 1

        # 3. ROW A (TOP LAYER): CATEGORY DROPDOWN 
        cat_var = tk.StringVar(value="Weapon")
        self.weapon_dropdown_string_vars.append(cat_var)
        
        categories = self.get_weapon_options_alt()
        cat_drop = ttk.OptionMenu(self.weapon_container_frame, cat_var, "Weapon", *categories)
        cat_drop.grid(row=row_top, column=self.grid_col_item, sticky="w")
        self.weapon_dropdown_objects.append(cat_drop)

        cat_var.trace_add(
            "write", 
            lambda *args, cv=cat_var, r=idx: self.on_weapon_category_changed(
                selected_category=cv.get(), 
                row_number=r, 
                cluster_frame=self.weapon_container_frame
            )
        )

        # 4. ROW B (BOTTOM LAYER): WEAPON QTY TRACK + CALCULATION TRACE
        qty_var = tk.StringVar(value="0")
        self.weapon_qty_string_vars.append(qty_var)
        qty_var.trace_add("write", lambda *args, r=idx: self.on_select_sub_weapon_unified(row_number=idx))

        qty_ent = ttk.Entry(self.weapon_container_frame, textvariable=qty_var, width=3, justify="center")
        qty_ent.grid(row=row_bottom, column=self.grid_col_qty, sticky="w")
        self.weapon_qty_entry_objects.append(qty_ent)

        btn_up = tk.Button(self.weapon_container_frame, text="\u2191", command=lambda r=idx: self.on_button_sub_weapon_qty_unified(idx, direction="up"))
        btn_up.grid(row=row_bottom, column=self.grid_left_up_button, sticky="nsew")
        self.weapon_qty_up_button_objects.append(btn_up)
        
        btn_dn = tk.Button(self.weapon_container_frame, text="\u2193", command=lambda r=idx: self.on_button_sub_weapon_qty_unified(idx, direction="down"))
        btn_dn.grid(row=row_bottom, column=self.grid_left_down_button, sticky="nsew")
        self.weapon_qty_down_button_objects.append(btn_dn)

        # 5. AMMO QTY TRACK + SPIN BUTTONS + CALCULATION TRACE
        ammo_var = tk.StringVar(value="0")
        self.weapon_ammo_qty_string_vars.append(ammo_var)
        ammo_var.trace_add("write", lambda *args, r=idx: self.on_select_sub_weapon_unified(row_number=idx))
        
        ammo_ent = tk.Entry(self.weapon_container_frame, textvariable=ammo_var, width=3, justify="center")
        ammo_ent.grid(row=row_bottom, column=self.grid_col_weapon_ammo_entry, sticky="w")
        self.weapon_ammo_qty_entry_objects.append(ammo_ent)

        ammo_btn_up = tk.Button(self.weapon_container_frame, text="\u2191", command=lambda r=idx: self.on_button_ammo_qty_unified(idx, direction="up"))
        ammo_btn_up.grid(row=row_bottom, column=self.grid_col_weapon_ammo_qty_up, sticky="nsew")
        self.weapon_ammo_qty_up_button_objects.append(ammo_btn_up)

        ammo_btn_dn = tk.Button(self.weapon_container_frame, text="\u2193", command=lambda r=idx: self.on_button_ammo_qty_unified(idx, direction="down"))
        ammo_btn_dn.grid(row=row_bottom, column=self.grid_col_weapon_ammo_qty_down, sticky="nsew")
        self.weapon_ammo_qty_down_button_objects.append(ammo_btn_dn)

        # 6. EXTRA MAGS QTY TRACK + SPIN BUTTONS + CALCULATION TRACE
        mag_var = tk.StringVar(value="0")
        self.weapon_extra_mag_qty_string_vars.append(mag_var)
        mag_var.trace_add("write", lambda *args, r=idx: self.on_update_extra_mags_qty_unified(row_number=idx))
        
        mag_ent = tk.Entry(self.weapon_container_frame, textvariable=mag_var, width=3, justify="center")
        mag_ent.grid(row=row_bottom, column=self.grid_col_extra_mag_entry, sticky="w")
        self.weapon_extra_mag_qty_entry_objects.append(mag_ent)

        mag_btn_up = tk.Button(self.weapon_container_frame, text="\u2191", command=lambda r=idx: self.on_button_extra_mags_unified(idx, direction="up"))
        mag_btn_up.grid(row=row_bottom, column=self.grid_col_extra_mag_qty_up, sticky="nsew")
        self.weapon_extra_mag_qty_up_button_objects.append(mag_btn_up)

        mag_btn_dn = tk.Button(self.weapon_container_frame, text="\u2193", command=lambda r=idx: self.on_button_extra_mags_unified(idx, direction="down"))
        mag_btn_dn.grid(row=row_bottom, column=self.grid_col_extra_mag_qty_down, sticky="nsew")
        self.weapon_extra_mag_qty_down_button_objects.append(mag_btn_dn)

        # 7. STATISTICS FIELDS SHIFTED BACK INTO THEIR CONSTANT TRACK MARKS
        lbl_cost = tk.Label(self.weapon_container_frame, text="0", width=8, anchor="w")
        lbl_cost.grid(row=row_bottom, column=self.grid_col_cost, sticky="w")
        self.weapon_cost_label_objects.append(lbl_cost)

        lbl_weight = tk.Label(self.weapon_container_frame, text="0", width=8, anchor="w")
        lbl_weight.grid(row=row_bottom, column=self.grid_col_weight, sticky="w")
        self.weapon_weight_label_objects.append(lbl_weight)

        lbl_spaces = tk.Label(self.weapon_container_frame, text="0", width=8, anchor="w")
        lbl_spaces.grid(row=row_bottom, column=self.grid_col_spaces, sticky="w")
        self.weapon_spaces_label_objects.append(lbl_spaces)

        # 8. FACING CONTROLLER 
        facing_var, facing_drop = self.add_weapon_facing_dropdown(canvas_type=self.weapon_container_frame, column_val=self.grid_col_dp, row_val=row_bottom)
        self.weapon_mount_dropdown_string_vars.append(facing_var)
        self.weapon_mount_dropdown_objects.append(facing_drop)

        # 9. DYNAMIC STATISTICS LABELS
        lbl_tohit = tk.Label(self.weapon_container_frame, text="-", width=6, anchor="w")
        lbl_tohit.grid(row=row_bottom, column=self.grid_col_power_factors, sticky="w")
        self.weapon_to_hit_label_objects.append(lbl_tohit)
        
        lbl_dmg = tk.Label(self.weapon_container_frame, text="-", anchor="w")
        lbl_dmg.grid(row=row_bottom, column=self.grid_col_base_mpg, sticky="w")
        self.weapon_damage_label_objects.append(lbl_dmg)

        lbl_dp = tk.Label(self.weapon_container_frame, text="0", width=8, anchor="w")
        lbl_dp.grid(row=row_bottom, column=self.grid_col_test_track, sticky="w")
        self.weapon_dp_label_objects.append(lbl_dp)

        # 10. DELETE BUTTON — spans both rows of this weapon's cluster
        del_btn = self.add_delete_button(
            self.weapon_container_frame, reference_widget=cat_drop,
            command=lambda r=idx: self.delete_weapon_row(r - 1),
            height=cat_drop.winfo_reqheight() + qty_ent.winfo_reqheight()
        )        
        self.weapon_delete_button_objects.append(del_btn)

        # Force update scroll region dimensions
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))

    def add_new_tc_row_header(self):
        """Add the header row for the Targeting Computer section (runs once,
        on the first TC row). Same core columns as Accessories (Item/Qty/
        Cost/Weight/Spaces/Notes), plus two more for the crew and weapon
        assignments -- reusing grid_col_max_weight/grid_col_power_factors,
        which ASSUMPTION: aren't otherwise used by any row-type sharing this
        vertical section of the sheet. Verify visually once run; if those
        columns collide with something else, swap in two different unused
        grid_col_* constants.
        """
        column_track_vars = [
            self.grid_col_item, self.grid_col_qty, self.grid_left_up_button, self.grid_left_down_button,
            self.grid_col_cost, self.grid_col_weight, self.grid_col_spaces,
            self.grid_col_max_weight, self.grid_col_power_factors, self.grid_col_dp,
        ]
        for c_idx in column_track_vars:
            global_width = self.second_frame.columnconfigure(c_idx, "minsize")
            self.tc_container_frame.columnconfigure(c_idx, minsize=global_width)
 
        headers_matrix = [
            ("Targeting Computer", 1, self.grid_col_item),
            ("Qty",                1, self.grid_col_qty),
            ("Cost",               1, self.grid_col_cost),
            ("Weight",             1, self.grid_col_weight),
            ("Spaces",             1, self.grid_col_spaces),
            ("Assigned Crew",      1, self.grid_col_max_weight),
            ("Assigned Weapon",    1, self.grid_col_power_factors),
            ("Notes",              1, self.grid_col_dp),
        ]
        for text, span, col_idx in headers_matrix:
            lbl = tk.Label(self.tc_container_frame, text=text, anchor="w")
            lbl.grid(row=1, column=col_idx, sticky="w", columnspan=span)
 
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
 
    def _tc_get_eligible_crew_options(self):
        """Returns (labels, id_by_label) for every non-Passenger crew row.
        Label embeds the crew row's stable crew_row_id ("Crew #<id>: Title")
        so it can be recovered later without a separate parallel list --
        mirrors how Links resolve id -> label for display."""
        labels = ["(none)"]
        id_by_label = {"(none)": None}
        for i, title_var in enumerate(getattr(self, "crew_dropdown_string_vars", [])):
            title = title_var.get()
            if title == "Passenger":
                continue
            crew_id = self.crew_row_ids[i]
            label = f"Crew #{crew_id}: {title}"
            labels.append(label)
            id_by_label[label] = crew_id
        return labels, id_by_label
 
    def _tc_get_weapon_system_options(self):
        """Returns (labels, id_by_label) for every current weapon/link,
        reusing the SAME pool Links and Bumper Triggers already use.
        include_links=True, same as Bumper Trigger -- a "weapon system" for
        a targeting computer's purposes can reasonably be a link (multiple
        guns firing as one action). Flag if that's not desired."""
        labels = ["(none)"]
        id_by_label = {"(none)": None}
        for action in self.scan_available_firing_actions(include_links=True):
            labels.append(action["label"])
            id_by_label[action["label"]] = action["id"]
        return labels, id_by_label
 
    def refresh_tc_row_crew_options(self, row_number: int):
        """Repopulates one TC row's Assigned Crew dropdown choices in place,
        without disturbing the current selection unless it's no longer
        valid (e.g. the assigned crew member became a Passenger or was
        deleted)."""
        labels, id_by_label = self._tc_get_eligible_crew_options()
        menu = self.tc_crew_dropdown_objects[row_number]["menu"]
        menu.delete(0, "end")
        var = self.tc_crew_string_vars[row_number]
        for label in labels:
            menu.add_command(label=label, command=tk._setit(var, label))
        if var.get() not in id_by_label:
            var.set("(none)")
 
    def refresh_tc_row_weapon_options(self, row_number: int):
        """Repopulates one TC row's Assigned Weapon dropdown choices in
        place, same pattern as refresh_tc_row_crew_options."""
        labels, id_by_label = self._tc_get_weapon_system_options()
        menu = self.tc_weapon_dropdown_objects[row_number]["menu"]
        menu.delete(0, "end")
        var = self.tc_weapon_string_vars[row_number]
        for label in labels:
            menu.add_command(label=label, command=tk._setit(var, label))
        if var.get() not in id_by_label:
            var.set("(none)")
 
    def refresh_all_tc_dropdowns(self):
        """Call this after ANY crew/weapon/link row is added, deleted, or
        (for crew) has its Title changed -- otherwise a TC row's Assigned
        Crew / Assigned Weapon choices go stale. Hook this in
        inside on_select_crew_unified()."""
        for row_number in range(len(self.tc_dropdown_string_vars)):
            self.refresh_tc_row_crew_options(row_number)
            self.refresh_tc_row_weapon_options(row_number)
 
    def add_new_tc_row(self):
        """Add a new dynamic Targeting Computer row. Bound to the
        '+ Add Targeting Computer Row' button."""
        if len(self.tc_dropdown_string_vars) == 0:
            self.add_new_tc_row_header()
            if not self.targeting_computers_list:
                self.get_targeting_computers_dictionaries()
 
        row_idx = len(self.tc_dropdown_string_vars) + 2  # row 0 = Add button, row 1 = header
        row_number_for_this_row = len(self.tc_dropdown_string_vars)
 
        self.tc_row_ids.append(self.next_tc_id)
        self.next_tc_id += 1
 
        # Computer type dropdown
        tc_name_list = [entry.get("Targeting Computer Name") for entry in self.targeting_computers_list]
        type_var = tk.StringVar(value=tc_name_list[0] if tc_name_list else "Targeting Computer")
        self.tc_dropdown_string_vars.append(type_var)
        cb_type = ttk.OptionMenu(self.tc_container_frame, type_var, type_var.get(), *tc_name_list)
        cb_type.grid(row=row_idx, column=self.grid_col_item, sticky="w")
        self.tc_dropdown_objects.append(cb_type)
 
        # Qty -- entry + spinners (same shape as Accessories)
        qty_var = tk.StringVar(value="1")
        self.tc_qty_string_vars.append(qty_var)
        ent_qty = ttk.Entry(self.tc_container_frame, textvariable=qty_var, width=5)
        ent_qty.grid(row=row_idx, column=self.grid_col_qty, sticky="w")
        self.tc_qty_entry_objects.append(ent_qty)
 
        btn_up = tk.Button(
            self.tc_container_frame, text="\u2191",
            command=lambda r=row_number_for_this_row: self.on_button_targeting_computer_qty_unified(r, direction="up")
        )
        btn_up.grid(row=row_idx, column=self.grid_left_up_button, sticky="nsew")
        self.tc_qty_up_button_objects.append(btn_up)
 
        btn_dn = tk.Button(
            self.tc_container_frame, text="\u2193",
            command=lambda r=row_number_for_this_row: self.on_button_targeting_computer_qty_unified(r, direction="down")
        )
        btn_dn.grid(row=row_idx, column=self.grid_left_down_button, sticky="nsew")
        self.tc_qty_down_button_objects.append(btn_dn)
 
        # Cost / Weight / Spaces -- computed, not directly editable
        lbl_cost = tk.Label(self.tc_container_frame, text="", width=8, anchor="w")
        lbl_cost.grid(row=row_idx, column=self.grid_col_cost, sticky="w")
        self.tc_cost_label_objects.append(lbl_cost)
 
        lbl_weight = tk.Label(self.tc_container_frame, text="", width=8, anchor="w")
        lbl_weight.grid(row=row_idx, column=self.grid_col_weight, sticky="w")
        self.tc_weight_label_objects.append(lbl_weight)
 
        lbl_spaces = tk.Label(self.tc_container_frame, text="", width=8, anchor="w")
        lbl_spaces.grid(row=row_idx, column=self.grid_col_spaces, sticky="w")
        self.tc_spaces_label_objects.append(lbl_spaces)
 
        # Assigned Crew dropdown (excludes Passengers)
        crew_labels, _ = self._tc_get_eligible_crew_options()
        crew_var = tk.StringVar(value="(none)")
        self.tc_crew_string_vars.append(crew_var)
        cb_crew = ttk.OptionMenu(self.tc_container_frame, crew_var, "(none)", *crew_labels)
        cb_crew.grid(row=row_idx, column=self.grid_col_max_weight, sticky="w")
        self.tc_crew_dropdown_objects.append(cb_crew)
 
        # Assigned Weapon System dropdown (same pool as Links/Bumper Triggers)
        weapon_labels, _ = self._tc_get_weapon_system_options()
        weapon_var = tk.StringVar(value="(none)")
        self.tc_weapon_string_vars.append(weapon_var)
        cb_weapon = ttk.OptionMenu(self.tc_container_frame, weapon_var, "(none)", *weapon_labels)
        cb_weapon.grid(row=row_idx, column=self.grid_col_power_factors, sticky="w")
        self.tc_weapon_dropdown_objects.append(cb_weapon)
 
        # Notes -- same span as Accessories
        notes_span = self.grid_col_last_column - self.grid_col_dp + 1
        lbl_notes = tk.Label(self.tc_container_frame, text="", anchor="w")
        lbl_notes.grid(row=row_idx, column=self.grid_col_dp, sticky="w", columnspan=notes_span)
        self.tc_notes_label_objects.append(lbl_notes)
 
        del_btn = self.add_delete_button(
            self.tc_container_frame, reference_widget=cb_type,
            command=lambda r=row_number_for_this_row: self.delete_tc_row(r)
        )
        self.tc_delete_button_objects.append(del_btn)
 
        type_var.trace_add(
            "write", lambda *args, r=row_number_for_this_row: self.on_select_targeting_computer_unitied(row_number=r)
        )
        qty_var.trace_add(
            "write", lambda *args, r=row_number_for_this_row: self.on_select_targeting_computer_unitied(row_number=r)
        )
 
        self.tc_rows_count += 1
 
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
 
        self.on_select_targeting_computer_unitied(row_number=row_number_for_this_row)
 
    def delete_tc_row(self, row_index: int):
        """Deletes the targeting computer row at 0-based row_index,
        rebuilding the section from surviving data."""
        surviving_rows = []
        for i in range(len(self.tc_dropdown_string_vars)):
            if i == row_index:
                continue
            surviving_rows.append({
                "type":   self.tc_dropdown_string_vars[i].get(),
                "qty":    self.tc_qty_string_vars[i].get(),
                "crew":   self.tc_crew_string_vars[i].get(),
                "weapon": self.tc_weapon_string_vars[i].get(),
            })
 
        if hasattr(self, 'tc_container_frame') and self.tc_container_frame is not None:
            self.tc_container_frame.grid_forget()
            self.tc_container_frame.destroy()
 
        self.tc_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.tc_container_frame.grid(row=self.targeting_computer_row, column=0, columnspan=30, sticky="nsew")

        self.add_tc_btn = tk.Button(self.tc_container_frame, text="➕ Add Targeting Computer Row", command=self.add_new_tc_row, bg="#e1f5fe")
        self.add_tc_btn.grid(row=0, column=self.grid_col_item, sticky="w", padx=5, pady=5)
 
        self.next_tc_id = 1
        self.tc_row_ids = []
        self.tc_dropdown_string_vars = []
        self.tc_dropdown_objects = []
        self.tc_qty_string_vars = []
        self.tc_qty_entry_objects = []
        self.tc_qty_up_button_objects = []
        self.tc_qty_down_button_objects = []
        self.tc_cost_label_objects = []
        self.tc_weight_label_objects = []
        self.tc_spaces_label_objects = []
        self.tc_notes_label_objects = []
        self.tc_crew_string_vars = []
        self.tc_crew_dropdown_objects = []
        self.tc_weapon_string_vars = []
        self.tc_weapon_dropdown_objects = []
        self.tc_delete_button_objects = []
        self.tc_rows_count = 0
 
        self.is_loading = True
        for row_data in surviving_rows:
            self.add_new_tc_row()
            idx = len(self.tc_dropdown_string_vars) - 1
            self.tc_dropdown_string_vars[idx].set(row_data["type"])
            self.tc_qty_string_vars[idx].set(row_data["qty"])
            self.tc_crew_string_vars[idx].set(row_data["crew"])
            self.tc_weapon_string_vars[idx].set(row_data["weapon"])
        self.is_loading = False
 
        for idx in range(len(self.tc_dropdown_string_vars)):
            self.on_select_targeting_computer_unitied(row_number=idx)
 
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
        self.recalculate()
 
    def on_button_targeting_computer_qty_unified(self, row_number: int, direction: str):
        """Handles up/down arrow clicks for a targeting computer row's qty."""
        var = self.tc_qty_string_vars[row_number]
        current_val = self.to_int(var.get(), default=0)
        new_val = current_val + 1 if direction == "up" else max(0, current_val - 1)
        var.set(str(new_val))
        self.on_select_targeting_computer_unitied(row_number=row_number)
 
    def on_select_targeting_computer_unitied(self, row_number: int):
        """Runs whenever a targeting computer row's type or qty changes.
        Calculates cost/weight/spaces for this row and updates the screen
        labels, matching on_select_accessory_unified's math."""
        if getattr(self, 'is_loading', False):
            return
 
        idx = row_number
        selected_type = self.tc_dropdown_string_vars[idx].get()
        qty = self.to_int(self.tc_qty_string_vars[idx].get(), default=0)
 
        tc_stats = next(
            (entry for entry in self.targeting_computers_list if entry.get("Targeting Computer Name") == selected_type),
            None
        )
        if not tc_stats:
            tc_stats = {"Cost": 0, "Weight": 0, "Space": 0.0, "Notes": ""}
 
        total_cost = self.to_float(tc_stats.get("Cost", 0)) * qty
        total_weight = self.to_float(tc_stats.get("Weight", 0)) * qty
        total_space = self.to_float(tc_stats.get("Space", 0)) * qty
 
        self.tc_cost_label_objects[idx].configure(text=f"{total_cost:g}")
        self.tc_weight_label_objects[idx].configure(text=f"{total_weight:g}")
        self.tc_spaces_label_objects[idx].configure(text=f"{total_space:g}")
        self.tc_notes_label_objects[idx].configure(text=str(tc_stats.get("Notes", "")))
 
        self.recalculate()
 
    def _tc_totals_for_recalculate(self):
        """Returns (total_cost, total_weight, total_space) across all TC
        rows -- call from recalculate() the same way accessories_data is
        summed, and append the three results into cost_list/weight_list/
        space_list respectively."""
        tc_data = []
        loop_max = len(self.tc_cost_label_objects)
        for loop_index in range(0, loop_max):
            tc_data.append({
                "cost":   self.to_float(self.tc_cost_label_objects[loop_index].cget("text")),
                "weight": self.to_float(self.tc_weight_label_objects[loop_index].cget("text")),
                "space":  self.to_float(self.tc_spaces_label_objects[loop_index].cget("text")),
            })
        return (
            sum(d["cost"] for d in tc_data),
            sum(d["weight"] for d in tc_data),
            sum(d["space"] for d in tc_data),
        )

    def delete_accessory_row(self, row_index: int):
        """Deletes the accessory row at 0-based row_index, rebuilding the section from surviving data."""
        row_index = row_index - 1
        surviving_rows = []
        for i in range(len(self.accessory_dropdown_string_vars)):
            if i == row_index:
                continue
            surviving_rows.append({
                "name": self.accessory_dropdown_string_vars[i].get(),
                "qty":  self.accessory_qty_string_vars[i].get(),
            })
    
        if hasattr(self, 'accessory_container_frame') and self.accessory_container_frame is not None:
            self.accessory_container_frame.grid_forget()
            self.accessory_container_frame.destroy()
    
        self.accessory_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.accessory_container_frame.grid(row=self.accessory_row, column=0, columnspan=30, sticky="nsew")
    
        self.accessory_rows_count = 0
        self.next_accessory_id = 1
        self.accessory_row_ids = []
        self.accessory_dropdown_string_vars = []
        self.accessory_qty_string_vars = []
        self.accessory_qty_up_button_objects = []
        self.accessory_qty_down_button_objects = []
        self.accessory_qty_entry_objects = []
        self.accessory_cost_label_objects = []
        self.accessory_weight_label_objects = []
        self.accessory_spaces_label_objects = []
        self.accessory_notes_label_objects = []
        self.accessory_hc_string_vars = []
        self.accessory_delete_button_objects = []
    
        self.add_accessory_btn = tk.Button(
            self.accessory_container_frame, text="➕ Add Accessory Row",
            command=self.add_new_accessory_row, bg="#e1f5fe"
        )
        self.add_accessory_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)
    
        self.is_loading = True
        for row_data in surviving_rows:
            self.add_new_accessory_row()
            idx = len(self.accessory_dropdown_string_vars) - 1
            self.accessory_dropdown_string_vars[idx].set(row_data["name"])
            self.accessory_qty_string_vars[idx].set(row_data["qty"])
        self.is_loading = False
    
        for idx in range(len(self.accessory_dropdown_string_vars)):
            self.on_select_accessory_unified(row_number=idx + 1)
    
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
        self.recalculate()

    def add_new_accessory_row(self):
        """Appends active accessory inputs directly to the matching frame partition row"""

        self.accessory_row_ids.append(self.next_accessory_id)
        self.next_accessory_id += 1

        # 1. FORCE THE INTERNAL ACCESSORY FRAME TO INNER-LOCK COLUMNS
        column_track_vars = [
            self.grid_col_item, self.grid_col_qty, self.grid_left_up_button,
            self.grid_left_down_button, self.grid_col_cost, self.grid_col_weight,
            self.grid_col_spaces, self.grid_col_dp
        ]
        for c_idx in column_track_vars:
            global_width = self.second_frame.columnconfigure(c_idx, "minsize")
            self.accessory_container_frame.columnconfigure(c_idx, minsize=global_width)

        # 2. TEMPLATE HEADERS GENERATION (RUNS ONLY ON ENTRY 1 AT THE TOP)
        if self.accessory_rows_count == 0:
            headers_matrix = [ #columnspan
                ("Accessory",   1, self.grid_col_item),
                ("Qty",         1, self.grid_col_qty),
                ("Cost",        1, self.grid_col_cost),
                ("Weight",      1, self.grid_col_weight),
                ("Spaces",      1, self.grid_col_spaces),
                ("Notes",       1, self.grid_col_dp),
            ]
            for text, span, col_idx in headers_matrix:
                lbl = tk.Label(self.accessory_container_frame, text=text, anchor="w")
                lbl.grid(row=1, column=col_idx, sticky="w", columnspan=span)

        self.accessory_rows_count += 1
        row_idx = self.accessory_rows_count + 1   # +1 reserves row=1 for the header

        qty_var = tk.StringVar(value="0")
        self.accessory_qty_string_vars.append(qty_var)

        name_var = tk.StringVar(value="Accessory")
        self.accessory_dropdown_string_vars.append(name_var)

        # Selectable Accessory Dropdown Box
        accessory_name_list = []
        for entry in self.accessories_list:
            accessory_name_list.append(entry.get("Accessory Name"))
        cb_accessory = ttk.OptionMenu(self.accessory_container_frame, name_var, "Accessory", *accessory_name_list)
        cb_accessory.grid(row=row_idx, column=self.grid_col_item, sticky="w")

        # Quantity Entry Selector Field
        ent_qty = ttk.Entry(self.accessory_container_frame, textvariable=qty_var, width=5)
        ent_qty.grid(row=row_idx, column=self.grid_col_qty)
        self.accessory_qty_entry_objects.append(ent_qty)

        btn_up = tk.Button(self.accessory_container_frame, text="\u2191", command=lambda r=row_idx: self.on_button_accessory_qty_unified(row_idx, direction="up"))
        btn_up.grid(row=row_idx, column=self.grid_left_up_button, sticky="nsew")
        self.accessory_qty_up_button_objects.append(btn_up)
        
        btn_dn = tk.Button(self.accessory_container_frame, text="\u2193", command=lambda r=row_idx: self.on_button_accessory_qty_unified(row_idx, direction="down"))
        btn_dn.grid(row=row_idx, column=self.grid_left_down_button, sticky="nsew")
        self.accessory_qty_down_button_objects.append(btn_dn)

        # 7. STATISTICS FIELDS SHIFTED BACK INTO THEIR CONSTANT TRACK MARKS
        lbl_cost = tk.Label(self.accessory_container_frame, text="", width=8, anchor="w")
        lbl_cost.grid(row=row_idx, column=self.grid_col_cost, sticky="w")
        self.accessory_cost_label_objects.append(lbl_cost)

        lbl_weight = tk.Label(self.accessory_container_frame, text="", width=8, anchor="w")
        lbl_weight.grid(row=row_idx, column=self.grid_col_weight, sticky="w")
        self.accessory_weight_label_objects.append(lbl_weight)

        lbl_spaces = tk.Label(self.accessory_container_frame, text="", width=8, anchor="w")
        lbl_spaces.grid(row=row_idx, column=self.grid_col_spaces, sticky="w")
        self.accessory_spaces_label_objects.append(lbl_spaces)

        notes_span = self.grid_col_last_column - self.grid_col_dp + 1
        lbl_notes = tk.Label(self.accessory_container_frame, text="", anchor="w")
        lbl_notes.grid(row=row_idx, column=self.grid_col_dp, sticky="w", columnspan=notes_span)
        self.accessory_notes_label_objects.append(lbl_notes)

        lbl_hc = tk.StringVar(self.accessory_container_frame)
        self.accessory_hc_string_vars.append(lbl_hc)

        # 4. Instant Screen Geometry Sync Pass
        name_var.trace_add("write", lambda *args, r=row_idx: self.on_select_accessory_unified(row_number=row_idx))
        qty_var.trace_add("write", lambda *args, r=row_idx: self.on_select_accessory_unified(row_number=row_idx))

        del_btn = self.add_delete_button(
            self.accessory_container_frame, reference_widget=cb_accessory,
            command=lambda r=row_idx-1: self.delete_accessory_row(row_index=r)
        )
        self.accessory_delete_button_objects.append(del_btn)

        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))

    def on_button_accessory_qty_unified(self, row_number: int, direction: str):
        """
        Handles up/down arrow button clicks for weapon quantities across all rows.
        """
        var_name = self.accessory_qty_string_vars[row_number-2]
            
        try:
            var_value_str = var_name.get()
            current_val = int(var_value_str)
        except (ValueError, tk.TclError):
            current_val = 0

        new_val = current_val + 1 if direction == "up" else max(0, current_val - 1)
        var_name.set(str(new_val))
        if hasattr(self, "on_select_accessory_unified"): 
            self.on_select_accessory_unified(row_number=row_number)        

    def on_select_accessory_unified(self, row_number: int, *args):
        """
        Runs automatically whenever an accessory is picked.
        Calculates cost, weight, and spaces for this row and updates the screen labels.
        """
        if getattr(self, 'is_loading', False):
            return

        # 1. Safely retrieve the selected sub-weapon name string
        # We look it up from the array we built earlier
        index_value : int = row_number - 2
        if index_value <= len(self.accessory_dropdown_string_vars):
            selected_accessory = self.accessory_dropdown_string_vars[index_value].get()
        else:
            return

        # Get the category type to obtain the sub weapon data dictionary, from there once we know the selected weapon, get the weapon stats
        try: category_name = self.accessory_dropdown_string_vars[index_value].get() 
        except (IndexError, ValueError, tk.TclError): return #This is a systemic failure

        # 2. Grab current quantities from the tracking string variables
        try: qty = self.to_int(self.accessory_qty_string_vars[index_value].get())
        except (IndexError, ValueError, tk.TclError): qty = 0
    
        # 3. FETCH WEAPON BASE STATS FROM YOUR DATABASE
        # (Replace 'self.get_weapon_base_stats' with your actual dictionary/database lookup function)

        accessory_stats = next((entry for entry in self.accessories_list if entry["Accessory Name"] == selected_accessory), None)

        if not accessory_stats:
            # Fallback to zero if the item name isn't found
            accessory_stats = {"Cost": 0, "Weight": 0, "Space": 0.0, "DP": 0, "Notes": 0}
    
        # 4. MATH ENGINE CALCULATIONS
        total_cost   = int(c_res) if (c_res := self.to_float(accessory_stats["Cost"])   * qty).is_integer() else round(c_res, 2)
        total_weight = int(w_res) if (w_res := self.to_float(accessory_stats["Weight"]) * qty).is_integer() else round(w_res, 2)
        total_space  = int(s_res) if (s_res := self.to_float(accessory_stats["Space"])  * qty).is_integer() else round(s_res, 2)

        notes_str = accessory_stats["Notes"]
    
        # 5. REWRITE THE ROW LABELS ON SCREEN (Breaking the $0 loop!)
        if index_value <= len(self.accessory_cost_label_objects):
            cost_lbl = self.accessory_cost_label_objects[index_value]
            cost_lbl.config(text=f"{total_cost}")

        if index_value <= len(self.accessory_weight_label_objects):
            weight_lbl = self.accessory_weight_label_objects[index_value]
            weight_lbl.config(text=f"{total_weight}")

        if index_value <= len(self.accessory_spaces_label_objects):
            space_lbl = self.accessory_spaces_label_objects[index_value]
            space_lbl.config(text=f"{total_space}")

        if index_value <= len(self.accessory_notes_label_objects):
            notes_lbl = self.accessory_notes_label_objects[index_value]
            notes_lbl.config(text=f"{notes_str}")

        # 6. TRIGGER THE GLOBAL RECALCULATE ENGINE FOR VEHICLE TOTALS
        if hasattr(self, 'accessories_special_processing'):
            self.accessories_special_processing()

        if hasattr(self, 'recalculate'):
            self.recalculate()

    def add_new_link_row_header(self):
        """Add the header row for the Links section (runs once, on the first link row)."""
    
        # 1. FORCE THE INTERNAL LINK FRAME TO INNER-LOCK COLUMNS
        column_track_vars = [
            self.grid_col_item, self.grid_col_cost, self.grid_col_qty, self.grid_col_max_weight
        ]
        for c_idx in column_track_vars:
            global_width = self.second_frame.columnconfigure(c_idx, "minsize")
            self.links_container_frame.columnconfigure(c_idx, minsize=global_width)
    
        # 2. TEMPLATE HEADERS GENERATION (row 1 is permanently reserved for the header)
        headers_matrix = [
            ("Link",           1, self.grid_col_item),
            ("Link Selection", 1, self.grid_col_qty),
            ("Cost",           1, self.grid_col_max_weight),
        ]
        for text, span, col_idx in headers_matrix:
            lbl = tk.Label(self.links_container_frame, text=text, anchor="w")
            lbl.grid(row=1, column=col_idx, sticky="w", columnspan=span)
    
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
    
    def delete_link_row(self, row_index: int):
        """Deletes the link row at 0-based row_index, rebuilding the section from surviving data."""
        surviving_selections = []
        for i in range(len(self.link_selections)):
            if i == row_index:
                continue
            surviving_selections.append(list(self.link_selections[i]))
    
        if hasattr(self, 'links_container_frame') and self.links_container_frame is not None:
            self.links_container_frame.grid_forget()
            self.links_container_frame.destroy()
    
        self.links_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.links_container_frame.grid(row=self.links_row, column=0, columnspan=30, sticky="nsew")
    
        self.next_link_id = 1
        self.link_row_ids = []
        self.link_selections = []
        self.link_label_objects = []
        self.link_entry_vars = []
        self.links_combos = []
        self.link_delete_button_objects = []
        self.link_cost_label_objects = []
    
        self.add_link_btn = tk.Button(self.links_container_frame, text="➕ Add Link Row", command=self.add_new_link_row, bg="#e1f5fe")
        self.add_link_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)
    
        id_to_label = {a["id"]: a["label"] for a in self.scan_available_firing_actions(include_links=True)}
    
        for selections in surviving_selections:
            self.add_new_link_row()
            idx = len(self.link_selections) - 1
            self.link_selections[idx] = selections
            if selections:
                display_labels = [id_to_label.get(sid, sid) for sid in selections]
                self.link_entry_vars[idx].set(", ".join(display_labels))
            else:
                self.link_entry_vars[idx].set("Click Here to Create Link")
            self.refresh_link_cost_display(idx)
    
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
        self.recalculate()

    def add_new_link_row(self):
        """Add the meat of a link"""
        if len(self.links_combos) == 0:
            self.add_new_link_row_header()
    
        row_idx = len(self.links_combos) + 2   # row 0 = Add button, row 1 = header, data starts at 2
        row_number_for_this_row = len(self.links_combos)  # capture before append; used for the click-binding
    
        # Stable ID + per-row selections list — this is what open_link_selector needs to not crash
        self.link_row_ids.append(self.next_link_id)
        self.next_link_id += 1
        self.link_rows_count += 1
        self.link_selections.append([])
    
        lbl_link = tk.Label(self.links_container_frame, text=f"Link #{len(self.links_combos) + 1}:", anchor="w")
        lbl_link.grid(row=row_idx, column=self.grid_col_item, sticky="w")
        self.link_label_objects.append(lbl_link)
    
        entry_var = tk.StringVar(value="Click Here to Create Link")
        self.link_entry_vars.append(entry_var)

        lbl_cost = tk.Label(self.links_container_frame, text="0", anchor="w", width=20)
        lbl_cost.grid(row=row_idx, column=self.grid_col_max_weight, sticky="w")
        self.link_cost_label_objects.append(lbl_cost)
    
        link_span = self.grid_col_test_track - self.grid_col_qty + 1
        entry = tk.Entry(self.links_container_frame, textvariable=entry_var, width=100, state="readonly", cursor="hand2")
        entry.grid(row=row_idx, column=self.grid_col_qty, columnspan=link_span, sticky="ew", padx=5, pady=2)
        entry.bind("<Button-1>", lambda event, idx=row_number_for_this_row: self.open_link_selector(event, idx))
        self.links_combos.append(entry)
        
        del_btn = self.add_delete_button(
            self.links_container_frame, reference_widget=entry,
            command=lambda r=row_number_for_this_row: self.delete_link_row(r)
        )
        self.link_delete_button_objects.append(del_btn)

        self.refresh_link_cost_display(row_number_for_this_row)

        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))

    def refresh_link_cost_display(self, row_number: int):
        """Updates one link row's Cost label to show the actual dollar
        amount AND whether it qualifies as a Smart Link -- bold green
        text for a genuine smart link, plain gray for an ordinary one or
        an empty/not-yet-configured link."""
        selections = self.link_selections[row_number]
        label = self.link_cost_label_objects[row_number]
 
        if len(selections) < 2:
            label.configure(text="$0", fg="#666666", font=("TkDefaultFont", 9))
            return
 
        cost = self.compute_link_cost(selections)
        if self.link_qualifies_for_smart_link(selections):
            label.configure(text=f"${cost} \u2014 SMART LINK", fg="#0a7d2c", font=("TkDefaultFont", 9, "bold"))
        else:
            label.configure(text=f"${cost} \u2014 Regular Link", fg="#666666", font=("TkDefaultFont", 9))

    def update_link_dropdowns(self, *args):
        """Refreshes every link's displayed Cost/Smart-Link status.
        Called from the end of recalculate(), so this fires whenever
        anything relevant changes (weapons added/removed, facings
        changed, link selections edited, etc.).
 
        NOTE: kept the original function name (despite it no longer
        being about dropdowns at all) to avoid needing to also change
        recalculate()'s call site -- this function's old body was dead
        code from an earlier Links UI design and referenced widgets
        (self.link_dropdown_sources, self.selected_link_source, etc.)
        that don't exist anywhere in the current codebase.
        """
        for i in range(self.link_rows_count):
            self.refresh_link_cost_display(i)

    def add_new_bt_row_header(self):
        """Add the header row for the Bumper Trigger section (runs once, on the first BT row)."""

        # 1. FORCE THE INTERNAL BT FRAME TO INNER-LOCK COLUMNS
        column_track_vars = [
            self.grid_col_item, self.grid_col_cost, self.grid_col_qty
        ]
        for c_idx in column_track_vars:
            global_width = self.second_frame.columnconfigure(c_idx, "minsize")
            self.bt_container_frame.columnconfigure(c_idx, minsize=global_width)   # was links_container_frame

        # 2. TEMPLATE HEADERS GENERATION (row 1 is permanently reserved for the header)
        headers_matrix = [
            ("Bumper Trigger",           1, self.grid_col_item),
            ("Facing",                   1, self.grid_col_qty),
            ("Bumper Trigger Selection", 1, self.grid_right_qty),   # see note below re: grid_right_qty
        ]

        
        for text, span, col_idx in headers_matrix:
            lbl = tk.Label(self.bt_container_frame, text=text, anchor="w")
            lbl.grid(row=1, column=col_idx, sticky="w", columnspan=span)

        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
    
    def delete_bt_row(self, row_index: int):
        """Deletes the bumper trigger row at 0-based row_index, rebuilding the section from surviving data."""
        surviving_rows = []
        for i in range(len(self.bt_selections)):
            if i == row_index:
                continue
            surviving_rows.append({
                "selections": list(self.bt_selections[i]),
                "facing": self.bt_facing[i].get() if i < len(self.bt_facing) else "Facing",
            })
    
        if hasattr(self, 'bt_container_frame') and self.bt_container_frame is not None:
            self.bt_container_frame.grid_forget()
            self.bt_container_frame.destroy()
    
        self.bt_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.bt_container_frame.grid(row=self.bumper_trigger_row, column=0, columnspan=30, sticky="nsew")
    
        self.bt_selections = []
        self.bt_entry_vars = []
        self.bt_entry_fields = []
        self.bt_label_objects = []
        self.bt_facing = []
        self.bt_delete_button_objects = []
    
        self.add_bt_btn = tk.Button(
            self.bt_container_frame, text="➕ Add Bumper Trigger",
            command=self.add_new_bt_row, bg="#e1f5fe"
        )
        self.add_bt_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)
    
        id_to_label = {a["id"]: a["label"] for a in self.scan_available_firing_actions(include_links=True)}
    
        for row_data in surviving_rows:
            self.add_new_bt_row()
            idx = len(self.bt_selections) - 1
            self.bt_selections[idx] = row_data["selections"]
            if row_data["selections"]:
                display_labels = [id_to_label.get(cid, cid) for cid in row_data["selections"]]
                self.bt_entry_vars[idx].set(", ".join(display_labels))
            else:
                self.bt_entry_vars[idx].set("Click Here to Create Bumper Trigger")
            self.bt_facing[idx].set(row_data["facing"])
    
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
        self.recalculate()

    def add_new_bt_row(self):
        """Add the meat of a bumper trigger"""
        if len(self.bt_selections) == 0:
            self.add_new_bt_row_header()
    
        row_idx = len(self.bt_selections) + 2   # row 0 = Add button, row 1 = header, data starts at 2
        row_number_for_this_row = len(self.bt_selections)  # capture before append; used for the click-binding
    
        self.bt_selections.append([])
    
        lbl_bt = tk.Label(self.bt_container_frame, text=f"Bumper Trigger #{row_number_for_this_row + 1}:", anchor="w")
        lbl_bt.grid(row=row_idx, column=self.grid_col_item, sticky="w")
        self.bt_label_objects.append(lbl_bt)
    
        facing = tk.StringVar()
        facing.set("Facing")
        options = ["Facing", "Front", "Back", "Left", "Right", "Top", "Underbody"]
        dropdown = ttk.OptionMenu(self.bt_container_frame, facing, "Facing", *options)
        dropdown.grid(column=self.grid_col_qty, row=row_idx, sticky="w")
        self.bt_facing.append(facing)
    
        entry_var = tk.StringVar(value="Click Here to Create Bumper Trigger")
        self.bt_entry_vars.append(entry_var)
    
        bt_span = self.grid_col_test_track - self.grid_right_qty + 1
        entry = tk.Entry(self.bt_container_frame, textvariable=entry_var, width=100, state="readonly", cursor="hand2")
        entry.grid(row=row_idx, column=self.grid_right_qty, columnspan=bt_span, sticky="ew", padx=5, pady=2)
        entry.bind("<Button-1>", lambda event, idx=row_number_for_this_row: self.open_bt_selector(event, idx))
        self.bt_entry_fields.append(entry)
    
        del_btn = self.add_delete_button(
            self.bt_container_frame, reference_widget=entry,
            command=lambda r=row_number_for_this_row: self.delete_bt_row(r)
        )
        self.bt_delete_button_objects.append(del_btn)

        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
    
    def on_select_component_armor_unified(self, row_number: int):
        """Fires when the CA type dropdown, Spaces qty, or Count qty change for a given row."""
        idx = row_number
    
        name = self.ca_dropdown_string_vars[idx].get()
        ca_stats = next((entry for entry in self.component_armor_list if entry.get("Component Armor") == name), None)
        if ca_stats:
            self.ca_cost_per_unit_string_vars[idx].set(str(ca_stats.get("Cost", 0)))
            self.ca_weight_per_unit_string_vars[idx].set(str(ca_stats.get("Weight", 0)))
        else:
            self.ca_cost_per_unit_string_vars[idx].set("0")
            self.ca_weight_per_unit_string_vars[idx].set("0")
    
        self.calculate_component_armor_unified(idx)
    
    def calculate_component_armor_unified(self, row_number: int):
        idx = row_number
        BASE_COST_PER_POINT = 5
        BASE_WEIGHT_PER_POINT = 2

        space_qty = self.to_int(self.ca_spaces_qty_string_vars[idx].get(), default=0)
        count_qty = self.to_int(self.ca_count_qty_string_vars[idx].get(), default=0)
        cost_adjustment = self.to_float(self.ca_cost_per_unit_string_vars[idx].get(), default=0.0)
        weight_adjustment = self.to_float(self.ca_weight_per_unit_string_vars[idx].get(), default=0.0)
    
        if space_qty > 0 and count_qty > 0:
            ca_dp = count_qty
            ca_spaces = 0.5 if self.is_cycle else 1
            ca_cost = space_qty * count_qty * cost_adjustment * BASE_COST_PER_POINT
            ca_weight = space_qty * count_qty * weight_adjustment * BASE_WEIGHT_PER_POINT
        else:
            ca_dp = 0
            ca_spaces = 0
            ca_cost = 0.0
            ca_weight = 0.0
    
        self.ca_cost_label_objects[idx].configure(text=self.float_to_str(ca_cost))
        self.ca_weight_label_objects[idx].configure(text=self.float_to_str(ca_weight))
        self.ca_dp_label_objects[idx].configure(text=str(ca_dp))
        self.ca_space_label_objects[idx].configure(text=str(ca_spaces))
        self.recalculate()
    
    def on_button_component_armor_spaces_qty_unified(self, row_number: int, direction: str):
        idx = row_number
        current_val = self.to_int(self.ca_spaces_qty_string_vars[idx].get(), default=0)
        new_val = current_val + 1 if direction == "up" else current_val - 1
        new_val = max(0, min(new_val, 10))
        self.ca_spaces_qty_string_vars[idx].set(str(new_val))
    
    def on_button_component_armor_count_qty_unified(self, row_number: int, direction: str):
        idx = row_number
        current_val = self.to_int(self.ca_count_qty_string_vars[idx].get(), default=0)

        if direction == "up":
            new_val = current_val + 1
            weight_adjustment = self.to_float(self.ca_weight_per_unit_string_vars[idx].get(), default=0.0)

            BASE_WEIGHT_PER_POINT = 2
            actual_weight_per_point = weight_adjustment * BASE_WEIGHT_PER_POINT

            if new_val * actual_weight_per_point > 20.0:
                new_val = current_val
        else:
            new_val = max(current_val - 1, 0)

        self.ca_count_qty_string_vars[idx].set(str(new_val))
    
    def delete_ca_row(self, row_index: int):
        """Deletes the component armor row at 0-based row_index, rebuilding the section from surviving data."""
        surviving_rows = []
        for i in range(len(self.ca_dropdown_string_vars)):
            if i == row_index:
                continue
            surviving_rows.append({
                "type":       self.ca_dropdown_string_vars[i].get(),
                "facing":     self.ca_facing_string_vars[i].get(),
                "spaces_qty": self.ca_spaces_qty_string_vars[i].get(),
                "count_qty":  self.ca_count_qty_string_vars[i].get(),
            })
    
        if hasattr(self, 'ca_container_frame') and self.ca_container_frame is not None:
            self.ca_container_frame.grid_forget()
            self.ca_container_frame.destroy()
    
        self.ca_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.ca_container_frame.grid(row=self.component_armor_row, column=0, columnspan=30, sticky="nsew")
    
        self.next_ca_id = 1
        self.ca_row_ids = []
        self.ca_dropdown_string_vars = []
        self.ca_dropdown_objects = []
        self.ca_facing_string_vars = []
        self.ca_cost_per_unit_string_vars = []
        self.ca_weight_per_unit_string_vars = []
        self.ca_spaces_qty_string_vars = []
        self.ca_spaces_qty_entry_objects = []
        self.ca_spaces_up_button_objects = []
        self.ca_spaces_down_button_objects = []
        self.ca_count_qty_string_vars = []
        self.ca_count_qty_entry_objects = []
        self.ca_count_up_button_objects = []
        self.ca_count_down_button_objects = []
        self.ca_cost_label_objects = []
        self.ca_weight_label_objects = []
        self.ca_space_label_objects = []
        self.ca_dp_label_objects = []
        self.ca_delete_button_objects = []
    
        self.add_ca_btn = tk.Button(
            self.ca_container_frame, text="➕ Add Component Armor Row",
            command=self.add_new_ca_row, bg="#e1f5fe"
        )
        self.add_ca_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)
    
        self.is_loading = True
        for row_data in surviving_rows:
            self.add_new_ca_row()
            idx = len(self.ca_dropdown_string_vars) - 1
            self.ca_dropdown_string_vars[idx].set(row_data["type"])
            self.ca_facing_string_vars[idx].set(row_data["facing"])
            self.ca_spaces_qty_string_vars[idx].set(row_data["spaces_qty"])
            self.ca_count_qty_string_vars[idx].set(row_data["count_qty"])
        self.is_loading = False
    
        for idx in range(len(self.ca_dropdown_string_vars)):
            self.on_select_component_armor_unified(row_number=idx)
    
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
        self.recalculate()

    def add_new_ca_row_header(self):
        """Add the header row for the Component Armor section (runs once, on the first CA row)."""
    
        column_track_vars = [
            self.grid_col_item, self.grid_col_max_weight, self.grid_col_qty,
            self.grid_left_up_button, self.grid_left_down_button,
            self.grid_right_qty, self.grid_right_up_button, self.grid_right_down_button,
            self.grid_col_cost, self.grid_col_weight, self.grid_col_spaces, self.grid_col_dp
        ]
        for c_idx in column_track_vars:
            global_width = self.second_frame.columnconfigure(c_idx, "minsize")
            self.ca_container_frame.columnconfigure(c_idx, minsize=global_width)
    
        headers_matrix = [
            ("Component Armor", 1, self.grid_col_item),
            ("Facing",          1, self.grid_col_max_weight),
            ("Spaces Qty",      3, self.grid_col_qty),
            ("Count Qty",       3, self.grid_right_qty),
            ("Cost",            1, self.grid_col_cost),
            ("Weight",          1, self.grid_col_weight),
            ("Spaces",          1, self.grid_col_spaces),
            ("DP",              1, self.grid_col_dp),
        ]
        for text, span, col_idx in headers_matrix:
            lbl = tk.Label(self.ca_container_frame, text=text, anchor="w")
            lbl.grid(row=1, column=col_idx, sticky="w", columnspan=span)
    
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
    
    def add_new_ca_row(self):
        """Add a new dynamic Component Armor row. Bound to the '+ Add Component Armor Row' button."""
        if len(self.ca_dropdown_string_vars) == 0:
            self.add_new_ca_row_header()
    
        row_idx = len(self.ca_dropdown_string_vars) + 2   # row 0 = Add button, row 1 = header, data starts at 2
        row_number_for_this_row = len(self.ca_dropdown_string_vars)
    
        self.ca_row_ids.append(self.next_ca_id)
        self.next_ca_id += 1
    
        up_arrow = "\u2191"
        down_arrow = "\u2193"
        options = self.get_component_armor_options()
    
        # Component armor type dropdown
        ca_var = tk.StringVar(value="Component Armor")
        self.ca_dropdown_string_vars.append(ca_var)
        ca_dropdown = ttk.OptionMenu(self.ca_container_frame, ca_var, "Component Armor", *options)
        ca_dropdown.grid(column=self.grid_col_item, row=row_idx, sticky="w")
        self.ca_dropdown_objects.append(ca_dropdown)
    
        # Facing dropdown — distinct option set from weapons/bumper triggers, per design
        facing_var = tk.StringVar(value="Facing")
        facing_options = ["Facing", "Front", "Back", "Left", "Right", "Top", "Underbody",
                           "Driver", "Gunner", "Driver & Gunner", "Power Plant", "Gas Tank"]
        facing_dropdown = ttk.OptionMenu(self.ca_container_frame, facing_var, "Facing", *facing_options)
        facing_dropdown.grid(column=self.grid_col_max_weight, row=row_idx, sticky="w")
        self.ca_facing_string_vars.append(facing_var)
    
        # Hidden per-unit cost/weight, populated whenever the CA type changes
        cost_per_unit_var = tk.StringVar(value="0")
        self.ca_cost_per_unit_string_vars.append(cost_per_unit_var)
    
        weight_per_unit_var = tk.StringVar(value="0")
        self.ca_weight_per_unit_string_vars.append(weight_per_unit_var)
    
        # Spaces qty — left-side entry + spinners
        spaces_var = tk.StringVar(value="0")
        self.ca_spaces_qty_string_vars.append(spaces_var)
        spaces_entry = ttk.Entry(self.ca_container_frame, textvariable=spaces_var, width=3, justify="center")
        spaces_entry.grid(column=self.grid_col_qty, row=row_idx, sticky="w")
        self.ca_spaces_qty_entry_objects.append(spaces_entry)
    
        spaces_up = tk.Button(self.ca_container_frame, text=up_arrow,
                               command=lambda r=row_number_for_this_row: self.on_button_component_armor_spaces_qty_unified(r, direction="up"))
        spaces_up.grid(column=self.grid_left_up_button, row=row_idx, sticky="nsew")
        self.ca_spaces_up_button_objects.append(spaces_up)
    
        spaces_dn = tk.Button(self.ca_container_frame, text=down_arrow,
                               command=lambda r=row_number_for_this_row: self.on_button_component_armor_spaces_qty_unified(r, direction="down"))
        spaces_dn.grid(column=self.grid_left_down_button, row=row_idx, sticky="nsew")
        self.ca_spaces_down_button_objects.append(spaces_dn)
    
        spaces_var.trace_add("write", lambda *args, r=row_number_for_this_row: self.on_select_component_armor_unified(row_number=r))
    
        # Count qty — right-side entry + spinners
        count_var = tk.StringVar(value="0")
        self.ca_count_qty_string_vars.append(count_var)
        count_entry = ttk.Entry(self.ca_container_frame, textvariable=count_var, width=3, justify="center")
        count_entry.grid(column=self.grid_right_qty, row=row_idx, sticky="w")
        self.ca_count_qty_entry_objects.append(count_entry)
    
        count_up = tk.Button(self.ca_container_frame, text=up_arrow,
                              command=lambda r=row_number_for_this_row: self.on_button_component_armor_count_qty_unified(r, direction="up"))
        count_up.grid(column=self.grid_right_up_button, row=row_idx, sticky="nsew")
        self.ca_count_up_button_objects.append(count_up)
    
        count_dn = tk.Button(self.ca_container_frame, text=down_arrow,
                              command=lambda r=row_number_for_this_row: self.on_button_component_armor_count_qty_unified(r, direction="down"))
        count_dn.grid(column=self.grid_right_down_button, row=row_idx, sticky="nsew")
        self.ca_count_down_button_objects.append(count_dn)
    
        count_var.trace_add("write", lambda *args, r=row_number_for_this_row: self.on_select_component_armor_unified(row_number=r))
    
        # Dropdown selection itself also drives recalculation (and per-unit cost/weight lookup)
        ca_var.trace_add("write", lambda *args, r=row_number_for_this_row: self.on_select_component_armor_unified(row_number=r))
    
        # Visible stat labels — display AND data store, replacing the old hidden/visible Label pairs
        lbl_cost = tk.Label(self.ca_container_frame, text="0", width=8, anchor="w")
        lbl_cost.grid(column=self.grid_col_cost, row=row_idx, sticky="w")
        self.ca_cost_label_objects.append(lbl_cost)
    
        lbl_weight = tk.Label(self.ca_container_frame, text="0", width=8, anchor="w")
        lbl_weight.grid(column=self.grid_col_weight, row=row_idx, sticky="w")
        self.ca_weight_label_objects.append(lbl_weight)
    
        lbl_space = tk.Label(self.ca_container_frame, text="0", width=8, anchor="w")
        lbl_space.grid(column=self.grid_col_spaces, row=row_idx, sticky="w")
        self.ca_space_label_objects.append(lbl_space)
    
        lbl_dp = tk.Label(self.ca_container_frame, text="0", width=8, anchor="w")
        lbl_dp.grid(column=self.grid_col_dp, row=row_idx, sticky="w")
        self.ca_dp_label_objects.append(lbl_dp)

        del_btn = self.add_delete_button(
            self.ca_container_frame, reference_widget=ca_dropdown,
            command=lambda r=row_number_for_this_row: self.delete_ca_row(r)
        )
        self.ca_delete_button_objects.append(del_btn)

        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
    
    def delete_rb_row(self, row_index: int):
        """Deletes the rocket booster row at 0-based row_index, rebuilding the section from surviving data."""
        surviving_rows = []
        for i in range(len(self.rb_pounds_qty_string_vars)):
            if i == row_index:
                continue
            surviving_rows.append({
                "pounds": self.rb_pounds_qty_string_vars[i].get(),
                "facing": self.rb_facing_string_vars[i].get(),
            })
    
        if hasattr(self, 'rb_container_frame') and self.rb_container_frame is not None:
            self.rb_container_frame.grid_forget()
            self.rb_container_frame.destroy()
    
        self.rb_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.rb_container_frame.grid(row=self.rocket_booster_row, column=0, columnspan=30, sticky="nsew")
    
        self.next_rb_id = 1
        self.rb_row_ids = []
        self.rb_pounds_qty_string_vars = []
        self.rb_pounds_qty_entry_objects = []
        self.rb_pounds_up_button_objects = []
        self.rb_pounds_down_button_objects = []
        self.rb_facing_string_vars = []
        self.rb_cost_label_objects = []
        self.rb_weight_label_objects = []
        self.rb_space_label_objects = []
        self.rb_dp_label_objects = []
        self.rb_thrust_label_objects = []
        self.rb_delete_button_objects = []
    
        self.add_rb_btn = tk.Button(
            self.rb_container_frame, text="➕ Add Rocket Booster Row",
            command=self.add_new_rb_row, bg="#e1f5fe"
        )
        self.add_rb_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)
    
        self.is_loading = True
        for row_data in surviving_rows:
            self.add_new_rb_row()
            idx = len(self.rb_pounds_qty_string_vars) - 1
            self.rb_pounds_qty_string_vars[idx].set(row_data["pounds"])
            self.rb_facing_string_vars[idx].set(row_data["facing"])
        self.is_loading = False
    
        for idx in range(len(self.rb_pounds_qty_string_vars)):
            self.on_select_rocket_booster_pounds_unified(row_number=idx)
    
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
        self.recalculate()

    def add_new_rb_row_header(self):
        """Add the header row for the Rocket Booster section (runs once, on the first RB row)."""
    
        column_track_vars = [
            self.grid_col_item, self.grid_col_qty, self.grid_col_max_weight,
            self.grid_left_up_button, self.grid_left_down_button,
            self.grid_col_cost, self.grid_col_weight, self.grid_col_spaces,
            self.grid_col_dp, self.grid_col_power_factors
        ]
        for c_idx in column_track_vars:
            global_width = self.second_frame.columnconfigure(c_idx, "minsize")
            self.rb_container_frame.columnconfigure(c_idx, minsize=global_width)
    
        headers_matrix = [
            ("Rocket Boosters", 1, self.grid_col_item),
            ("Lbs",             1, self.grid_col_qty),
            ("Facing",          1, self.grid_col_max_weight),
            ("Cost",            1, self.grid_col_cost),
            ("Weight",          1, self.grid_col_weight),
            ("Spaces",          1, self.grid_col_spaces),
            ("DP",              1, self.grid_col_dp),
            ("Thrust MPH",      1, self.grid_col_power_factors),
        ]
        for text, span, col_idx in headers_matrix:
            lbl = tk.Label(self.rb_container_frame, text=text, anchor="w")
            lbl.grid(row=1, column=col_idx, sticky="w", columnspan=span)
    
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
    
    def add_new_rb_row(self):
        """Add a new dynamic Rocket Booster row. Bound to the '+ Add Rocket Booster Row' button."""
        if len(self.rb_pounds_qty_string_vars) == 0:
            self.add_new_rb_row_header()
    
        row_idx = len(self.rb_pounds_qty_string_vars) + 2
        row_number_for_this_row = len(self.rb_pounds_qty_string_vars)
    
        self.rb_row_ids.append(self.next_rb_id)
        self.next_rb_id += 1
    
        up_arrow = "\u2191"
        down_arrow = "\u2193"
    
        # Pounds qty entry + spinners
        pounds_var = tk.StringVar(value="0")
        self.rb_pounds_qty_string_vars.append(pounds_var)
        pounds_entry = ttk.Entry(self.rb_container_frame, textvariable=pounds_var, width=4, justify="center")
        pounds_entry.grid(column=self.grid_col_qty, row=row_idx, sticky="w")
        self.rb_pounds_qty_entry_objects.append(pounds_entry)
    
        pounds_up = tk.Button(self.rb_container_frame, text=up_arrow,
                               command=lambda r=row_number_for_this_row: self.on_button_rocket_booster_pounds_qty_unified(r, direction="up"))
        pounds_up.grid(column=self.grid_left_up_button, row=row_idx, sticky="nsew")
        self.rb_pounds_up_button_objects.append(pounds_up)
    
        pounds_dn = tk.Button(self.rb_container_frame, text=down_arrow,
                               command=lambda r=row_number_for_this_row: self.on_button_rocket_booster_pounds_qty_unified(r, direction="down"))
        pounds_dn.grid(column=self.grid_left_down_button, row=row_idx, sticky="nsew")
        self.rb_pounds_down_button_objects.append(pounds_dn)
    
        pounds_var.trace_add("write", lambda *args, r=row_number_for_this_row: self.on_select_rocket_booster_pounds_unified(row_number=r))
    
        # Facing dropdown
        facing_var = tk.StringVar(value="Facing")
        facing_options = ["Facing", "Front", "Back", "Left", "Right", "Top", "Underbody"]
        facing_dropdown = ttk.OptionMenu(self.rb_container_frame, facing_var, "Facing", *facing_options)
        facing_dropdown.grid(column=self.grid_col_max_weight, row=row_idx, sticky="w")
        self.rb_facing_string_vars.append(facing_var)
    
        # Stat labels — display AND data store
        lbl_cost = tk.Label(self.rb_container_frame, text="0", width=8, anchor="w")
        lbl_cost.grid(column=self.grid_col_cost, row=row_idx, sticky="w")
        self.rb_cost_label_objects.append(lbl_cost)
    
        lbl_weight = tk.Label(self.rb_container_frame, text="0", width=8, anchor="w")
        lbl_weight.grid(column=self.grid_col_weight, row=row_idx, sticky="w")
        self.rb_weight_label_objects.append(lbl_weight)
    
        lbl_space = tk.Label(self.rb_container_frame, text="0", width=8, anchor="w")
        lbl_space.grid(column=self.grid_col_spaces, row=row_idx, sticky="w")
        self.rb_space_label_objects.append(lbl_space)
    
        lbl_dp = tk.Label(self.rb_container_frame, text="0", width=8, anchor="w")
        lbl_dp.grid(column=self.grid_col_dp, row=row_idx, sticky="w")
        self.rb_dp_label_objects.append(lbl_dp)
    
        lbl_thrust = tk.Label(self.rb_container_frame, text="0", width=8, anchor="w")
        lbl_thrust.grid(column=self.grid_col_power_factors, row=row_idx, sticky="w")
        self.rb_thrust_label_objects.append(lbl_thrust)
    
        del_btn = self.add_delete_button(
            self.rb_container_frame, reference_widget=pounds_entry,
            command=lambda r=row_number_for_this_row: self.delete_rb_row(r)
        )
        self.rb_delete_button_objects.append(del_btn)
    
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
    
    def on_select_rocket_booster_pounds_unified(self, row_number: int):
        """Recalculates cost/weight/space/dp for one Rocket Booster row (thrust is handled separately, globally)."""
        idx = row_number
        lbs = self.to_int(self.rb_pounds_qty_string_vars[idx].get(), default=0)
    
        cost = 25 * lbs
        weight = lbs
    
        if lbs == 0:
            space_value = 0
        elif lbs <= 100:
            space_value = 1
        else:
            space_value = math.ceil(lbs / 100.0)
    
        self.rb_cost_label_objects[idx].configure(text=str(cost))
        self.rb_weight_label_objects[idx].configure(text=str(weight))
        self.rb_space_label_objects[idx].configure(text=str(space_value))
        self.rb_dp_label_objects[idx].configure(text=str(space_value))
    
        self.recalculate()
    
    def update_all_rocket_booster_thrust(self):
        """Recalculates thrust for every Rocket Booster row using the current total vehicle weight.
        Must be called AFTER total weight has been fully summed for this recalculate() pass."""
        current_total_weight = self.to_float(self.label_total_weight.cget("text"), default=0.0)
    
        for idx in range(len(self.rb_pounds_qty_string_vars)):
            lbs = self.to_int(self.rb_pounds_qty_string_vars[idx].get(), default=0)
    
            if current_total_weight > 0.0:
                thrust_value = int(lbs * 1000 / current_total_weight)
            else:
                thrust_value = 0
            thrust_value = math.floor(thrust_value / 5) * 5
    
            self.rb_thrust_label_objects[idx].configure(text=str(thrust_value))

    def on_button_rocket_booster_pounds_qty_unified(self, row_number: int, direction: str):
        idx = row_number
        current_val = self.to_int(self.rb_pounds_qty_string_vars[idx].get(), default=0)
        new_val = current_val + 1 if direction == "up" else max(current_val - 1, 0)
        self.rb_pounds_qty_string_vars[idx].set(str(new_val))
        # trace on rb_pounds_qty_string_vars[idx] fires on_select_rocket_booster_pounds_unified automatically
        
    def delete_pe_row(self, row_index: int):
        """Deletes the personal equipment row at 0-based row_index, rebuilding the section from surviving data."""
        surviving_rows = []
        for i in range(len(self.pe_dropdown_string_vars)):
            if i == row_index:
                continue
            surviving_rows.append({
                "selection": self.pe_dropdown_string_vars[i].get(),
                "qty":       self.pe_qty_string_vars[i].get(),
            })
    
        saved_age_value = getattr(self, 'var_alternate_grenade_equivalent', None)
        saved_age_value = saved_age_value.get() if saved_age_value is not None else "0"
    
        if hasattr(self, 'pe_container_frame') and self.pe_container_frame is not None:
            self.pe_container_frame.grid_forget()
            self.pe_container_frame.destroy()
    
        self.pe_container_frame = tk.Frame(self.second_frame, bg=self.second_frame.cget('bg'))
        self.pe_container_frame.grid(row=self.pe_row, column=0, columnspan=30, sticky="nsew")
    
        self.age_value = 0
        self.next_pe_id = 1
        self.pe_row_ids = []
        self.pe_dropdown_string_vars = []
        self.pe_dropdown_objects = []
        self.pe_qty_string_vars = []
        self.pe_qty_entry_objects = []
        self.pe_qty_up_button_objects = []
        self.pe_qty_down_button_objects = []
        self.pe_hidden_name_string_vars = []
        self.pe_hidden_cost_string_vars = []
        self.pe_hidden_weight_string_vars = []
        self.pe_hidden_ge_string_vars = []
        self.pe_hidden_to_hit_string_vars = []
        self.pe_hidden_damage_string_vars = []
        self.pe_hidden_shots_string_vars = []
        self.pe_hidden_cps_string_vars = []
        self.pe_hidden_wps_string_vars = []
        self.pe_hidden_notes_string_vars = []
        self.pe_cost_label_objects = []
        self.pe_weight_label_objects = []
        self.pe_ge_label_objects = []
        self.pe_to_hit_label_objects = []
        self.pe_damage_label_objects = []
        self.pe_shots_label_objects = []
        self.pe_cps_label_objects = []
        self.pe_wps_label_objects = []
        self.pe_notes_label_objects = []
        self.pe_delete_button_objects = []
    
        self.add_pe_btn = tk.Button(
            self.pe_container_frame, text="➕ Add Personal Equipment Row",
            command=self.add_new_pe_row, bg="#e1f5fe"
        )
        self.add_pe_btn.grid(row=0, column=self.grid_col_item, columnspan=1, sticky="w", padx=5, pady=5)
    
        self.is_loading = True
        for row_data in surviving_rows:
            self.add_new_pe_row()  # first call recreates the header + checkbox
            idx = len(self.pe_dropdown_string_vars) - 1
            self.pe_dropdown_string_vars[idx].set(row_data["selection"])
            self.pe_qty_string_vars[idx].set(row_data["qty"])
        self.is_loading = False
    
        if hasattr(self, 'var_alternate_grenade_equivalent'):
            self.var_alternate_grenade_equivalent.set(saved_age_value)
            self.var_alternate_grenade_equivalent_changed_unified()
            # this call also runs calculate_pe_unified for every surviving row
        else:
            for idx in range(len(self.pe_dropdown_string_vars)):
                self.calculate_pe_unified(idx)
    
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
        self.recalculate()

    def add_new_pe_row_header(self):
        """Add the header row for Personal Equipment (runs once, on the first PE row),
        plus the Alternate Grenade Equivalent checkbox."""
    
        column_track_vars = [
            self.grid_col_item, self.grid_col_qty, self.grid_left_up_button, self.grid_left_down_button,
            self.grid_col_cost, self.grid_col_weight, self.grid_col_spaces, self.grid_col_dp,
            self.grid_col_max_weight, self.grid_col_power_factors, self.grid_col_base_mpg,
            self.grid_col_test_track, self.grid_col_test_track_numbers
        ]
        for c_idx in column_track_vars:
            global_width = self.second_frame.columnconfigure(c_idx, "minsize")
            self.pe_container_frame.columnconfigure(c_idx, minsize=global_width)
    
        self.check_alternate_grenade_equivalent = tk.Checkbutton(
            self.pe_container_frame, text="Alternate Grenade Equivalent",
            variable=self.var_alternate_grenade_equivalent,
            command=self.var_alternate_grenade_equivalent_changed_unified, anchor="w"
        )
        self.check_alternate_grenade_equivalent.grid(row=1, column=self.grid_col_item, sticky="w", columnspan=3)
    
        headers_matrix = [
            ("Personal Equipment", 1, self.grid_col_item),
            ("Qty",                1, self.grid_col_qty),
            ("Cost",                1, self.grid_col_cost),
            ("Weight",              1, self.grid_col_weight),
            ("GE",                  1, self.grid_col_spaces),
            ("To-Hit",              1, self.grid_col_dp),
            ("Damage",              1, self.grid_col_max_weight),
            ("Shots",               1, self.grid_col_power_factors),
            ("CPS",                 1, self.grid_col_base_mpg),
            ("WPS",                 1, self.grid_col_test_track),
            ("Notes",               1, self.grid_col_test_track_numbers),
        ]
        for text, span, col_idx in headers_matrix:
            lbl = tk.Label(self.pe_container_frame, text=text, anchor="w")
            lbl.grid(row=2, column=col_idx, sticky="w", columnspan=span)
    
        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
    
    def add_new_pe_row(self):
        """Add a new dynamic Personal Equipment row. Bound to '+ Add Personal Equipment Row'."""
        if len(self.pe_dropdown_string_vars) == 0:
            self.add_new_pe_row_header()
    
        row_idx = len(self.pe_dropdown_string_vars) + 3   # row 0 = Add button, row 1 = checkbox, row 2 = header
        row_number_for_this_row = len(self.pe_dropdown_string_vars)
    
        self.pe_row_ids.append(self.next_pe_id)
        self.next_pe_id += 1
    
        up_arrow = "\u2191"
        down_arrow = "\u2193"
        options = self.get_personal_equipment_options()
    
        # Type dropdown
        pe_var = tk.StringVar(value="Personal Equipment")
        self.pe_dropdown_string_vars.append(pe_var)
        pe_dropdown = ttk.OptionMenu(self.pe_container_frame, pe_var, "Personal Equipment", *options)
        pe_dropdown.grid(column=self.grid_col_item, row=row_idx, sticky="w")
        self.pe_dropdown_objects.append(pe_dropdown)
    
        # Qty entry + spinners
        qty_var = tk.StringVar(value="0")
        self.pe_qty_string_vars.append(qty_var)
        qty_entry = ttk.Entry(self.pe_container_frame, textvariable=qty_var, width=3, justify="center")
        qty_entry.grid(column=self.grid_col_qty, row=row_idx, sticky="w")
        self.pe_qty_entry_objects.append(qty_entry)
    
        qty_up = tk.Button(self.pe_container_frame, text=up_arrow,
                            command=lambda r=row_number_for_this_row: self.on_button_pe_qty_unified(r, direction="up"))
        qty_up.grid(column=self.grid_left_up_button, row=row_idx, sticky="nsew")
        self.pe_qty_up_button_objects.append(qty_up)
    
        qty_dn = tk.Button(self.pe_container_frame, text=down_arrow,
                            command=lambda r=row_number_for_this_row: self.on_button_pe_qty_unified(r, direction="down"))
        qty_dn.grid(column=self.grid_left_down_button, row=row_idx, sticky="nsew")
        self.pe_qty_down_button_objects.append(qty_dn)
    
        qty_var.trace_add("write", lambda *args, r=row_number_for_this_row: self.calculate_pe_unified(r))
    
        # Hidden per-unit stats, populated on selection
        self.pe_hidden_name_string_vars.append(tk.StringVar(value=""))
        self.pe_hidden_cost_string_vars.append(tk.StringVar(value="0"))
        self.pe_hidden_weight_string_vars.append(tk.StringVar(value="0"))
        self.pe_hidden_ge_string_vars.append(tk.StringVar(value="0"))
        self.pe_hidden_to_hit_string_vars.append(tk.StringVar(value="0"))
        self.pe_hidden_damage_string_vars.append(tk.StringVar(value=""))
        self.pe_hidden_shots_string_vars.append(tk.StringVar(value="0"))
        self.pe_hidden_cps_string_vars.append(tk.StringVar(value="0"))
        self.pe_hidden_wps_string_vars.append(tk.StringVar(value="0"))
        self.pe_hidden_notes_string_vars.append(tk.StringVar(value=""))
    
        # Visible stat labels — display AND data store
        lbl_cost = tk.Label(self.pe_container_frame, text="0", width=8, anchor="w")
        lbl_cost.grid(column=self.grid_col_cost, row=row_idx, sticky="w")
        self.pe_cost_label_objects.append(lbl_cost)
    
        lbl_weight = tk.Label(self.pe_container_frame, text="0", width=8, anchor="w")
        lbl_weight.grid(column=self.grid_col_weight, row=row_idx, sticky="w")
        self.pe_weight_label_objects.append(lbl_weight)
    
        lbl_ge = tk.Label(self.pe_container_frame, text="0", width=6, anchor="w")
        lbl_ge.grid(column=self.grid_col_spaces, row=row_idx, sticky="w")
        self.pe_ge_label_objects.append(lbl_ge)
    
        lbl_to_hit = tk.Label(self.pe_container_frame, text="0", width=6, anchor="w")
        lbl_to_hit.grid(column=self.grid_col_dp, row=row_idx, sticky="w")
        self.pe_to_hit_label_objects.append(lbl_to_hit)
    
        lbl_damage = tk.Label(self.pe_container_frame, text="", width=6, anchor="w")
        lbl_damage.grid(column=self.grid_col_max_weight, row=row_idx, sticky="w")
        self.pe_damage_label_objects.append(lbl_damage)
    
        lbl_shots = tk.Label(self.pe_container_frame, text="", width=6, anchor="w")
        lbl_shots.grid(column=self.grid_col_power_factors, row=row_idx, sticky="w")
        self.pe_shots_label_objects.append(lbl_shots)
    
        lbl_cps = tk.Label(self.pe_container_frame, text="", width=6, anchor="w")
        lbl_cps.grid(column=self.grid_col_base_mpg, row=row_idx, sticky="w")
        self.pe_cps_label_objects.append(lbl_cps)
    
        lbl_wps = tk.Label(self.pe_container_frame, text="", width=6, anchor="w")
        lbl_wps.grid(column=self.grid_col_test_track, row=row_idx, sticky="w")
        self.pe_wps_label_objects.append(lbl_wps)
    
        notes_span = self.grid_col_last_column - self.grid_col_test_track_numbers + 1
        lbl_notes = tk.Label(self.pe_container_frame, text="", anchor="w")
        lbl_notes.grid(column=self.grid_col_test_track_numbers, row=row_idx, sticky="w", columnspan=notes_span)
        self.pe_notes_label_objects.append(lbl_notes)    
        pe_var.trace_add("write", lambda *args, r=row_number_for_this_row: self.on_select_pe_unified(r))
    
        del_btn = self.add_delete_button(
            self.pe_container_frame, reference_widget=pe_dropdown,
            command=lambda r=row_number_for_this_row: self.delete_pe_row(r)
        )
        self.pe_delete_button_objects.append(del_btn)

        self.root.update_idletasks()
        self.my_canvas.configure(scrollregion=self.my_canvas.bbox("all"))
    
    def on_select_pe_unified(self, row_number: int):
        idx = row_number
        selected_value = self.pe_dropdown_string_vars[idx].get()
    
        for entry in self.personal_equipment_list:
            if entry.get("Item") == selected_value:
                self.pe_hidden_name_string_vars[idx].set(str(entry.get("Item")))
                self.pe_hidden_cost_string_vars[idx].set(str(entry.get("Cost")))
                self.pe_hidden_weight_string_vars[idx].set(str(entry.get("Weight")))
                self.pe_hidden_ge_string_vars[idx].set(str(entry.get("GE")))
                self.pe_hidden_to_hit_string_vars[idx].set(str(entry.get("To-Hit")))
                self.pe_hidden_damage_string_vars[idx].set(str(entry.get("Damage")))
                self.pe_hidden_shots_string_vars[idx].set(str(entry.get("Shots")))
                self.pe_hidden_cps_string_vars[idx].set(str(entry.get("CPS")))
                self.pe_hidden_wps_string_vars[idx].set(str(entry.get("WPS")))
                self.pe_hidden_notes_string_vars[idx].set(str(entry.get("Notes")))
                break
    
        self.calculate_pe_unified(idx)
    
    def calculate_pe_unified(self, row_number: int):
        idx = row_number
        qty = self.to_int(self.pe_qty_string_vars[idx].get(), default=0)
    
        pe_cost = self.to_int(self.pe_hidden_cost_string_vars[idx].get(), default=0)
        if getattr(self, 'age_value', 0) == 1:
            pe_weight = self.to_int(self.pe_hidden_weight_string_vars[idx].get(), default=0)
        else:
            pe_weight = 0
        pe_ge = self.to_int(self.pe_hidden_ge_string_vars[idx].get(), default=0)
        pe_to_hit = self.pe_hidden_to_hit_string_vars[idx].get()
        pe_damage = self.pe_hidden_damage_string_vars[idx].get()
        pe_shots = self.pe_hidden_shots_string_vars[idx].get()
        pe_cps = self.pe_hidden_cps_string_vars[idx].get()
        pe_wps = self.pe_hidden_wps_string_vars[idx].get()
        pe_notes = self.pe_hidden_notes_string_vars[idx].get()
    
        self.pe_cost_label_objects[idx].configure(text=str(pe_cost * qty))
        self.pe_weight_label_objects[idx].configure(text=str(pe_weight * qty))
        self.pe_ge_label_objects[idx].configure(text=str(pe_ge * qty))
        self.pe_to_hit_label_objects[idx].configure(text=pe_to_hit)
        self.pe_damage_label_objects[idx].configure(text=pe_damage)
        self.pe_shots_label_objects[idx].configure(text=pe_shots)
        self.pe_cps_label_objects[idx].configure(text=pe_cps)
        self.pe_wps_label_objects[idx].configure(text=pe_wps)
        self.pe_notes_label_objects[idx].configure(text=pe_notes)
    
        self.recalculate()
    
    def on_button_pe_qty_unified(self, row_number: int, direction: str):
        idx = row_number
        current_val = self.to_int(self.pe_qty_string_vars[idx].get(), default=0)
        new_val = current_val + 1 if direction == "up" else max(current_val - 1, 0)
        self.pe_qty_string_vars[idx].set(str(new_val))
        # trace on pe_qty_string_vars[idx] fires calculate_pe_unified automatically
    
    def var_alternate_grenade_equivalent_changed_unified(self):
        """Examine the checkbox and recalculate every Personal Equipment row's weight accordingly."""
        self.age_value = self.to_int(self.var_alternate_grenade_equivalent.get(), default=0)
        for idx in range(len(self.pe_qty_string_vars)):
            self.calculate_pe_unified(idx)

    def _resolve_weapon_name_and_facing(self, action_id: str):
        """Given a weapon action id ("weapon-{row_id}-{unit}"), returns
        (base_weapon_name, facing) for whichever weapon row currently
        has that row_id, or (None, None) if it can't be resolved (e.g.
        the weapon was deleted after the link was created). Mirrors the
        exact row_id -> position lookup scan_available_firing_actions()
        already uses, just returning the raw values instead of a
        formatted label string."""
        parts = action_id.split("-")
        if len(parts) != 3 or parts[0] != "weapon":
            return None, None
        try:
            row_id = int(parts[1])
        except ValueError:
            return None, None
 
        if row_id not in self.weapon_row_ids:
            return None, None
        idx = self.weapon_row_ids.index(row_id)
 
        if idx >= len(self.sub_weapon_dropdown_string_vars):
            return None, None
        full_name = self.sub_weapon_dropdown_string_vars[idx].get()
 
        # "ammo type doesn't matter" -- strip the " - <variant>" suffix
        # (e.g. "Vulcan MG - Reg" / "Vulcan MG - HD" both become "Vulcan MG")
        base_name = full_name.split(" - ")[0].strip()
 
        facing = "Facing"
        if idx < len(self.weapon_mount_dropdown_string_vars):
            try:
                facing = self.weapon_mount_dropdown_string_vars[idx].get()
            except (AttributeError, tk.TclError):
                facing = "Facing"
 
        return base_name, facing
 
    def link_qualifies_for_smart_link(self, member_action_ids: list) -> bool:
        """True if every member of this link is the identical weapon
        (ammo type ignored) and their facings can all actually converge
        on one target -- see the ASSUMPTIONS note above for exactly what
        "can converge" means here."""
        resolved = [self._resolve_weapon_name_and_facing(aid) for aid in member_action_ids]
        if any(name is None for name, facing in resolved):
            return False  # a member couldn't be resolved -- be conservative
 
        names = {name for name, facing in resolved}
        if len(names) != 1:
            return False  # not all identical weapons
 
        facings = {facing for name, facing in resolved}
        if len(facings) <= 1:
            return False  # all same facing -- ordinary link, no smart targeting needed
 
        fixed_facings = facings - {"Top"}
        return len(fixed_facings) <= 1
 
    def compute_link_cost(self, member_action_ids: list) -> int:
        """Default cost for a link: $50 normally, $500 if it qualifies
        as a genuine Smart Link (identical weapons, facings that can
        actually converge on one target)."""
        if len(member_action_ids) < 2:
            return 0
        return 500 if self.link_qualifies_for_smart_link(member_action_ids) else 50

if __name__ == '__main__':
    print("Launching Python_Designer")
    local_designer: Python_Designer = Python_Designer()
    local_designer.launch_it()
    print('Leaving Python_Designer')
