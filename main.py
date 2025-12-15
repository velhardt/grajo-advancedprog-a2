from tkinter import *
from tkinter import ttk as ttk
from tkinter import messagebox
from PIL import Image, ImageTk
import urllib.request
import io
import requests
import re

# ================================================ #
# HELPER FUNCTIONS
# ================================================ #
def create_meal_card(page, meal):
    if 'strInstructions' not in meal: # uused in cases where the api doesnt fetch the full result and only gives out IDs
        meal_id = meal['idMeal']
        url = f'https://www.themealdb.com/api/json/v1/1/lookup.php?i={meal_id}'
        data = requests.get(url).json()
        if data['meals']:
            meal = data['meals'][0]
        else:
            return None
        
    name = meal.get('strMeal', 'Meal')
    category = meal.get('strCategory', 'Category')
    image = fetch_TKimage_fromurl(meal['strMealThumb'])

    ingredients = ''
    for i in range(1,21):
        ing = meal[f'strIngredient{i}'].strip()
        msr = meal[f'strMeasure{i}'].strip()
        if not ing or not ing.strip():
            continue
        if msr[0].isalpha():
            msr = msr.capitalize()
        ingredients += f'- {msr} {ing}\n'

    instructions = ''
    raw_instruction = meal['strInstructions']
    cut_instruction = re.sub(r'(\r\n|\r|\n)+', '\n', raw_instruction).strip().split('.')
    for i, inst in enumerate(cut_instruction):
        i += 1
        inst = inst.strip()
        if not inst: 
            continue
        instructions += f'{i}. {inst}\n'

    area = meal['strArea']
    tags = meal['strTags']
    if not tags:
        tags = 'n/a'
    else:
        tags = ', '.join(part.strip() for part in tags.split(','))
    c = card(page, image, name, category, ingredients, instructions, area, tags)
    return c

def create_index_card(page, index):
    # name = index['strIngredient']
    if 'strIngredient' in index:
        name = index['strIngredient']
    elif 'strArea' in index:
        name = index['strArea']
    elif 'strCategory' in index:
        name = index['strCategory']
    else:
        name = 'n/a'

    if 'strDescription' in index:
        raw_desc = index['strDescription']
        if not raw_desc:
            desc = 'n/a'
        else:
            desc = re.sub(r'(\r\n|\r|\n)+', '\n', raw_desc).strip()
    else:
        desc = ''

    c = index_card(page, name, desc)
    return c

def fetch_TKimage_fromurl(url, size=(225, 220)):
    with urllib.request.urlopen(url) as u:
        raw_data = u.read()
    image = Image.open(io.BytesIO(raw_data))
    image = image.resize(size, Image.Resampling.LANCZOS)
    return ImageTk.PhotoImage(image)


# ================================================ #
# MAIN APPLICATION
# ================================================ #
class main_app(Tk):
    def __init__(self):
        super().__init__()
        self.title("Meal Application")
        self.geometry("1150x890")
        self.resizable(False,False)

        # adjust main container weights
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # sidebar
        self.sidebar = sidebar(self)
        self.sidebar.grid(row=0, column=0, sticky="ns")

        # content container on the right
        self.content_container = content_container(self)
        self.content_container.grid(row=0, column=1, sticky="nsew")
        
        self.pages = {}
        for P in (HomePage, NameSearch, IngredientSearch, CategorySearch, AreaSearch, IngredientIndex, CategoryIndex, AreaIndex):
            page_name = P.__name__
            page = P(self.content_container, self)
            self.pages[page_name] = page
            page.grid(row=0,column=0, sticky='nsew')
        self.show_page('HomePage')

    def show_page(self, page_class):
        page = self.pages[page_class]
        page.tkraise()

        #change highlight
        self.sidebar.highlight_page(page_class)

# ================================================ #
# UI COMPONENTS
# ================================================ #
class sidebar(Frame): # sidebar to the left - never changes
    def __init__(self, parent):
        self.bgc = '#FAFAFA'
        self.fgc = '#F97316'
        self.unsel_fgc = '#cca88e'
        super().__init__(parent, bg=self.bgc, width=320)
        self.grid_propagate(False)
        self.grid_columnconfigure(0, weight=1)

        Label(self, text="Meals!", fg=self.fgc, bg=self.bgc, font=("Century Gothic Bold", 33), borderwidth=0).grid(row=0, pady=25, padx=30, sticky='w') # header

        home_page_btn = Button(self, text="Home Page", borderwidth=0, fg=self.fgc, bg=self.bgc, font=("Segoe UI Bold", 16), command=lambda: parent.show_page('HomePage'))
        home_page_btn.grid(row=1, sticky='w',padx=25)

        Label(self, text="", bg=self.bgc, fg=self.fgc).grid(row=2,pady=0) #spacer
        Label(self, text="Meal Lookup", bg=self.bgc, fg='#d67c3b', font=("Verdana", 11)).grid(row=5, sticky='w', padx=30, pady=0)

        name_search_btn = Button(self, text="Search by Name", borderwidth=0, fg=self.fgc, bg=self.bgc, font=("Segoe UI Bold", 16), command=lambda: parent.show_page('NameSearch'))
        name_search_btn.grid(row=6, sticky='w', padx=25, pady=0)

        ing_search_btn = Button(self, text="Search by Ingredient", borderwidth=0, fg=self.fgc, bg=self.bgc, font=("Segoe UI Bold", 16), command=lambda: parent.show_page('IngredientSearch'))
        ing_search_btn.grid(row=7, sticky='w', padx=25, pady=0)

        cat_search_btn = Button(self, text="Search by Category", borderwidth=0, fg=self.fgc, bg=self.bgc, font=("Segoe UI Bold", 16), command=lambda: parent.show_page('CategorySearch'))
        cat_search_btn.grid(row=8, sticky='w', padx=25, pady=0)

        area_search_btn = Button(self, text="Search by Area", borderwidth=0, fg=self.fgc, bg=self.bgc, font=("Segoe UI Bold", 16), command=lambda: parent.show_page('AreaSearch'))
        area_search_btn.grid(row=9, sticky='w', padx=25, pady=0)

        Label(self, text="", bg=self.bgc, fg=self.fgc).grid(row=10,pady=0) #spacer
        Label(self, text="Index", bg=self.bgc, fg='#d67c3b', font=("Verdana", 11)).grid(row=11, sticky='w', padx=30, pady=0)

        ingredients_btn = Button(self, text="Ingredients", borderwidth=0, fg=self.fgc, bg=self.bgc, font=("Segoe UI Bold", 16), command=lambda: parent.show_page('IngredientIndex'))
        ingredients_btn.grid(row=12, sticky='w', padx=25, pady=0)

        category_btn = Button(self, text="Categories", borderwidth=0, fg=self.fgc, bg=self.bgc, font=("Segoe UI Bold", 16), command=lambda: parent.show_page('CategoryIndex'))
        category_btn.grid(row=13, sticky='w', padx=25, pady=0)

        area_btn = Button(self, text="Areas", borderwidth=0, fg=self.fgc, bg=self.bgc, font=("Segoe UI Bold", 16), command=lambda: parent.show_page('AreaIndex'))
        area_btn.grid(row=14, sticky='w', padx=25, pady=0)
        # to reference and match sidebar buttons with their appropriate pages
        self.buttons = {}
        self.buttons['HomePage'] = home_page_btn
        self.buttons['NameSearch'] = name_search_btn
        self.buttons['IngredientSearch'] = ing_search_btn
        self.buttons['CategorySearch'] = cat_search_btn
        self.buttons['AreaSearch'] = area_search_btn

        self.buttons['IngredientIndex'] = ingredients_btn
        self.buttons['CategoryIndex'] = category_btn
        self.buttons['AreaIndex'] = area_btn

    def highlight_page(self, page_name):
        for name, btn in self.buttons.items():
            if name == page_name:
                btn.config(fg=self.fgc)
            else:
                btn.config(fg=self.unsel_fgc)
            
class content_container(Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.bgc = '#F9F1EB'
        self.fgc = '#F97316'
        self.configure(bg=self.bgc)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

class searchbar(Frame):
    def __init__(self, parent):
        super().__init__(parent)
        for i in range(5):
            self.columnconfigure(i, weight=1)

        self.entry = Entry(self, bg='white', fg='black')
        self.entry.grid(row=0,column=0, columnspan=4, sticky='we', ipady=4)

        self.searchbutton = Button(self, text="Search", command=lambda: self.get(), relief=GROOVE)
        self.searchbutton.grid(row=0, column=4, padx=5,pady=5,  sticky='we')
    
    def get(self):
        return self.entry.get()

class card_area(Frame):
    def __init__(self, parent):
        super().__init__(parent)

        self.canvas = Canvas(self, bg=parent.bgc, bd=1, relief=SOLID, width=None, height=None)
        self.scrollbar = Scrollbar(self, orient='vertical', command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.cardframe = Frame(self.canvas, bg=parent.bgc)
        self.window = self.canvas.create_window((0,0), window=self.cardframe, anchor='nw')

        self.canvas.grid(row=0,column=0,sticky='nsew')
        self.scrollbar.grid(row=0,column=1,sticky='ns')

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.cardframe.grid_columnconfigure(0, weight=1)
        self.cardframe.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        
        self.canvas.bind("<Configure>", self.on_canvas_configure)
        self.canvas.bind("<Enter>", lambda e: self.canvas.bind_all("<MouseWheel>", self._scroll))
        self.canvas.bind("<Leave>", lambda e: self.canvas.unbind_all("<MouseWheel>"))
    
    def on_canvas_configure(self, event):
        self.canvas.itemconfig(self.window, width=event.width)

    def _scroll(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), 'units')

class card(Frame):
    # def __init__(self, parent, image=None, mealname="Meal", mealcategory="Category"):
    def __init__(self, parent, image=None, mealname="Meal", mealcategory="Category", mealingredients="Ingredients", mealinstructions="Instructions", mealarea="Area", mealtags="", bgc='#F9F1EB', fgc='#F97316'):
        super().__init__(parent, bg=bgc, bd=1, relief=SOLID)
        self.grid_columnconfigure(0, weight=1)
    
        ## top row - has image and text ##
        self.headerframe = Frame(self)
        self.headerframe.config(bg=bgc, bd=1, relief=SOLID)
        self.headerframe.grid_columnconfigure(1, weight=1)
        self.image_ref = image
        self.img_label = Label(self.headerframe, image=self.image_ref, bg=bgc, bd=1, relief=SOLID)
        self.img_label.grid(row=0, rowspan=20, column=0, padx=5,pady=5, sticky='nw')

        self.mealname_label = Label(self.headerframe, text=mealname, font=("Century Gothic Bold", 25), bg=bgc, fg=fgc, justify=LEFT ,wraplength=445)
        self.mealname_label.grid(row=0,column=1, columnspan=4, sticky='w', padx=0, pady=0)
        
        self.mealcategory_label = Label(self.headerframe, text=f'Category: {mealcategory}', font=("Century Gothic", 17), bg=bgc, fg='#421c00', justify=LEFT)
        self.mealcategory_label.grid(row=1,column=1, columnspan=4, sticky='w', padx=0, pady=0)

        self.mealarea_label = Label(self.headerframe, text=f'Area: {mealarea}', font=("Century Gothic", 17), bg=bgc, fg='#421c00', justify=LEFT)
        self.mealarea_label.grid(row=2,column=1, columnspan=4, sticky='w', padx=0, pady=0)

        self.mealtag_label = Label(self.headerframe, text=f'Tags: {mealtags}', font=("Century Gothic", 17), bg=bgc, fg='#421c00', justify=LEFT, wraplength=445)
        self.mealtag_label.grid(row=3,column=1, columnspan=4, sticky='w', padx=0, pady=0)


        self.headerframe.grid(row=0,column=0, sticky='we', padx=5, pady=5)

        ## body row - has ingredients and instructions
        self.bodyframe = Frame(self)
        self.bodyframe.config(bg=bgc, bd=1, relief=SOLID)
        self.bodyframe.grid_columnconfigure(0, weight=0)

        self.ingredients_head_label = Label(self.bodyframe, text="Ingredients:", font=("Century Gothic Bold", 20), bg=bgc, fg=fgc, justify=LEFT)
        self.ingredients_head_label.grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.ingredients_label = Label(self.bodyframe, text=mealingredients, font=("Century Gothic", 17), bg=bgc, fg='#421c00', justify=LEFT, wraplength=500)
        self.ingredients_label.grid(row=1, column=0, padx=5, pady=5, sticky='w')

        self.instructions_head_label = Label(self.bodyframe, text="Instructions:", font=("Century Gothic Bold", 20), bg=bgc, fg=fgc, justify=LEFT)
        self.instructions_head_label.grid(row=2, column=0, padx=5, pady=5, sticky='w')
        self.instructions_label = Label(self.bodyframe, text=mealinstructions, font=("Century Gothic", 17), bg=bgc, fg='#421c00', justify=LEFT, wraplength=700)
        self.instructions_label.grid(row=3, column=0, padx=5, pady=5, sticky='w')

        self.bodyframe.grid(row=1,column=0, sticky='we', padx=5, pady=5)

class index_card(Frame):
    def __init__(self, parent, index_name="Name", index_desc="", bgc='#F9F1EB', fgc='#F97316'):
        super().__init__(parent, bg=bgc, bd=1, relief=SOLID)
        self.grid_columnconfigure(0, weight=1)

        self.index_name_label = Label(self, text=index_name, font=("Century Gothic Bold", 25), bg=bgc, fg=fgc, justify=LEFT, wraplength=500)
        self.index_name_label.grid(row=0, column=0, sticky='w', padx=5, pady=5)

        self.index_desc_label = Label(self, text=index_desc, font=("Century Gothic", 17), bg=bgc, fg='#421c00', justify=LEFT, wraplength=700)
        self.index_desc_label.grid(row=1,column=0, sticky='w', padx=5, pady=5)

# ================================================ #
# PAGE CLASSES
# ================================================ #
class HomePage(content_container):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        Label(self, text="Welcome to Meals!", bg=parent.bgc, fg=parent.fgc, font=("Century Gothic Bold", 33)).grid(row=0,column=0,padx=15,pady=25,sticky='w') #header
        Label(self, text="This application lets you search up recipes from TheMealDB with various means of search! Check the sidebar on the left to begin!",
              font=("Segoe UI", 16), wraplength=500, bg=parent.bgc, fg=parent.fgc, justify=LEFT).grid(row=1, column=0, padx=15, sticky='w')
        
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=0)
        self.grid_columnconfigure(0, weight=1)


class NameSearch(content_container):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.grid_columnconfigure(0, weight=1)

        Label(self,text="Search meal by name", bg=parent.bgc, fg=parent.fgc, font=("Century Gothic Bold", 33)).grid(row=0,column=0,padx=15, pady=(20,0), sticky='w')
        Label(self, text="Enter keywords in the search bar to find matching meals!",
              font=("Segoe UI", 16), wraplength=500, bg=parent.bgc, fg=parent.fgc, justify=LEFT).grid(row=1, column=0, padx=15, sticky='w')

        self.searchbar = searchbar(self)
        self.searchbar.grid(row=2,column=0, sticky='ew', padx=15, pady=15)

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=0)
        self.grid_rowconfigure(3, weight=1)

        self.card_area = card_area(self)
        self.card_area.grid(row=3,column=0, padx=15, pady=15, sticky='nsew')
        self.searchbar.searchbutton.configure(command=self.display_cards)

    def display_cards(self):
        query = self.searchbar.get() 
        for w in self.card_area.cardframe.winfo_children():
            w.destroy()           

        url = f'https://www.themealdb.com/api/json/v1/1/search.php?s={query}' # will return a list of meals with the given name
        data = requests.get(url).json()
        if data['meals'] == None:
            messagebox.showerror(":(", "No meals found with given keyword.")
            return
        else:
            for i, meal in enumerate(data['meals']):
                c = create_meal_card(self.card_area.cardframe, meal)
                c.grid(row=i, sticky='ew', pady=5, padx=5)

class IngredientSearch(content_container):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.grid_columnconfigure(0, weight=1)

        Label(self,text="Search meal by ingredient", bg=parent.bgc, fg=parent.fgc, font=("Century Gothic Bold", 33)).grid(row=0,column=0,padx=15, pady=(20,0), sticky='w')
        Label(self, text="Enter keywords in the search bar to find meals containing given ingredient!",
              font=("Segoe UI", 16), wraplength=500, bg=parent.bgc, fg=parent.fgc, justify=LEFT).grid(row=1, column=0, padx=15, sticky='w')

        self.searchbar = searchbar(self)
        self.searchbar.grid(row=2,column=0, sticky='ew', padx=15, pady=15)

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=0)
        self.grid_rowconfigure(3, weight=1)

        self.card_area = card_area(self)
        self.card_area.grid(row=3,column=0, padx=15, pady=15, sticky='nsew')
        self.searchbar.searchbutton.configure(command=self.display_cards)

    def display_cards(self):
        query = self.searchbar.get()
        for w in self.card_area.cardframe.winfo_children():
            w.destroy()   

        url = f'https://www.themealdb.com/api/json/v1/1/filter.php?i={query}' # will return a list of meals with the given name
        data = requests.get(url).json()
        if data['meals'] == None:
            messagebox.showerror(":(", "No meals found with given ingredient.")
            return
        else:
            for i, meal in enumerate(data['meals']):
                c = create_meal_card(self.card_area.cardframe, meal)
                c.grid(row=i, sticky='ew', pady=5, padx=5)

class CategorySearch(content_container):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.grid_columnconfigure(0, weight=1)

        Label(self,text="Search meal by category", bg=parent.bgc, fg=parent.fgc, font=("Century Gothic Bold", 33)).grid(row=0,column=0,padx=15, pady=(20,0), sticky='w')
        Label(self, text="Enter keywords in the search bar to find meals within the given category!",
              font=("Segoe UI", 16), wraplength=500, bg=parent.bgc, fg=parent.fgc, justify=LEFT).grid(row=1, column=0, padx=15, sticky='w')

        self.searchbar = searchbar(self)
        self.searchbar.grid(row=2,column=0, sticky='ew', padx=15, pady=15)

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=0)
        self.grid_rowconfigure(3, weight=1)

        self.card_area = card_area(self)
        self.card_area.grid(row=3,column=0, padx=15, pady=15, sticky='nsew')
        self.searchbar.searchbutton.configure(command=self.display_cards)

    def display_cards(self):
        query = self.searchbar.get()
        for w in self.card_area.cardframe.winfo_children():
            w.destroy()
        
        url = f'https://www.themealdb.com/api/json/v1/1/filter.php?c={query}'
        data = requests.get(url).json()
        if data['meals'] == None:
            messagebox.showerror(":(", "No meals found in given category.")
            return
        else:
            for i, meal in enumerate(data['meals']):
                c = create_meal_card(self.card_area.cardframe, meal)
                c.grid(row=i, sticky='ew', pady=5, padx=5)

class AreaSearch(content_container):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.grid_columnconfigure(0, weight=1)

        Label(self,text="Search meal by area", bg=parent.bgc, fg=parent.fgc, font=("Century Gothic Bold", 33)).grid(row=0,column=0,padx=15, pady=(20,0), sticky='w')
        Label(self, text="Enter keywords in the search bar to find meals within the given area!",
              font=("Segoe UI", 16), wraplength=500, bg=parent.bgc, fg=parent.fgc, justify=LEFT).grid(row=1, column=0, padx=15, sticky='w')

        self.searchbar = searchbar(self)
        self.searchbar.grid(row=2,column=0, sticky='ew', padx=15, pady=15)

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=0)
        self.grid_rowconfigure(3, weight=1)

        self.card_area = card_area(self)
        self.card_area.grid(row=3,column=0, padx=15, pady=15, sticky='nsew')
        self.searchbar.searchbutton.configure(command=self.display_cards)

    def display_cards(self):
        query = self.searchbar.get()
        for w in self.card_area.cardframe.winfo_children():
            w.destroy()
        
        url = f'https://www.themealdb.com/api/json/v1/1/filter.php?a={query}'
        data = requests.get(url).json()
        if data['meals'] == None:
            messagebox.showerror(":(", "No meals found in given area.")
            return
        else:
            for i, meal in enumerate(data['meals']):
                c = create_meal_card(self.card_area.cardframe, meal)
                c.grid(row=i, sticky='ew', pady=5, padx=5)

class IngredientIndex(content_container):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.grid_columnconfigure(0, weight=1)
        Label(self,text="Ingredient Index", bg=parent.bgc, fg=parent.fgc, font=("Century Gothic Bold", 33)).grid(row=0,column=0,padx=15, pady=(20,0), sticky='w')
        Label(self, text="Listed are all the available ingredients within the database.",
              font=("Segoe UI", 16), wraplength=500, bg=parent.bgc, fg=parent.fgc, justify=LEFT).grid(row=1, column=0, padx=15, sticky='w')
        self.card_area = card_area(self)
        self.card_area.grid(row=3,column=0, padx=15, pady=15, sticky='nsew')
        
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=0)
        self.grid_rowconfigure(3, weight=1)

        url = 'https://www.themealdb.com/api/json/v1/1/list.php?i=list'
        data = requests.get(url).json()
        for i, index in enumerate(data['meals']):
            c = create_index_card(self.card_area.cardframe, index)
            c.grid(row=i, sticky='ew',pady=5,padx=5)

class CategoryIndex(content_container):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.grid_columnconfigure(0, weight=1)
        Label(self,text="Category Index", bg=parent.bgc, fg=parent.fgc, font=("Century Gothic Bold", 33)).grid(row=0,column=0,padx=15, pady=(20,0), sticky='w')
        Label(self, text="Listed are all the available meal categories within the database.",
              font=("Segoe UI", 16), wraplength=500, bg=parent.bgc, fg=parent.fgc, justify=LEFT).grid(row=1, column=0, padx=15, sticky='w')
        self.card_area = card_area(self)
        self.card_area.grid(row=3,column=0, padx=15, pady=15, sticky='nsew')
        
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=0)
        self.grid_rowconfigure(3, weight=1)

        url = 'https://www.themealdb.com/api/json/v1/1/list.php?c=list'
        data = requests.get(url).json()
        for i, index in enumerate(data['meals']):
            c = create_index_card(self.card_area.cardframe, index)
            c.grid(row=i, sticky='ew',pady=5,padx=5)

class AreaIndex(content_container):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.grid_columnconfigure(0, weight=1)
        Label(self,text="Area Index", bg=parent.bgc, fg=parent.fgc, font=("Century Gothic Bold", 33)).grid(row=0,column=0,padx=15, pady=(20,0), sticky='w')
        Label(self, text="Listed are all the available meal areas within the database.",
              font=("Segoe UI", 16), wraplength=500, bg=parent.bgc, fg=parent.fgc, justify=LEFT).grid(row=1, column=0, padx=15, sticky='w')
        self.card_area = card_area(self)
        self.card_area.grid(row=3,column=0, padx=15, pady=15, sticky='nsew')
        
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=0)
        self.grid_rowconfigure(3, weight=1)

        url = 'https://www.themealdb.com/api/json/v1/1/list.php?a=list'
        data = requests.get(url).json()
        for i, index in enumerate(data['meals']):
            c = create_index_card(self.card_area.cardframe, index)
            c.grid(row=i, sticky='ew',pady=5,padx=5)

# ================================================ #
# INITIALIZE PROGRAM
# ================================================ #
if __name__ == "__main__":
    app = main_app()
    app.mainloop()