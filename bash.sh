# 1. Find where customtkinter is hiding
CTK_PATH=$(/Users/aditya/miniconda3/bin/python -c "import customtkinter; print(customtkinter.__path__[0])")

# 2. Build the App
# --windowed: This tells Mac "This is a GUI app, do not open a black terminal window"
# --add-data: This copies the customtkinter themes so your popups look right
/Users/aditya/miniconda3/bin/pyinstaller --noconsole --onefile --windowed --add-data "$CTK_PATH:customtkinter" game.py