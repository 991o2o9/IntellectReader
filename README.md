# 🧠 IntellectReader

**IntellectReader** is a desktop application for searching and reading information with support for short and detailed modes, favorites, search history, and analytics. The app features a modern **pixel-style retro interface** with smooth animations and user-friendly navigation.

## ✨ Key Features

- 🔍 **Smart Search** — search for information on the internet with automatic extraction of core content
- 📝 **Two Processing Modes**:

  - **Brief Mode** — concise summary of the material
  - **Detailed Mode** — full article content

- 🔖 **Favorites** — save and categorize articles
- 📜 **Search History** — automatically saves all queries
- 📈 **Analytics** — detailed usage statistics
- 🌓 **Dark/Light Theme** — easy theme switching
- 🔌 **Plugin System** — support for various information sources (Wikipedia and more)

## 🖼️ Screenshots

The app features a **unique pixelated retro-game interface** combined with modern UX and smooth transitions.

## 📋 Requirements

- **Python 3.8+**
- **Operating System**: Windows, Linux, or macOS
- **Internet connection** (for content retrieval)

## 🚀 Quick Start

### Install Dependencies

1. Clone the repository or download the project:

   ```bash
   git clone <repository-url>
   cd IntellectReader
   ```

2. Create a virtual environment (recommended):

   ```bash
   # Linux/Mac
   python3 -m venv venv
   source venv/bin/activate

   # Windows
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

### Run the Application

#### Option 1: Run from Source

```bash
python intellectreader.py
```

The app will automatically:

- Start a Flask server on port **9090**
- Launch a PyQt6 window with the built-in web interface

#### Option 2: Run Only the Server

```bash
python server.py
```

Then open your browser and go to:
`http://127.0.0.1:9090`

## 📦 Building an Executable

For detailed build instructions, see [BUILD.md](BUILD.md)

### Quick Build

```bash
# Use the provided build script
python build_exe.py

# Or use the .spec file
pyinstaller IntellectReader.spec
```

After building, the executable will appear in the `dist/` folder:

- **Windows**: `dist/IntellectReader.exe`
- **Linux**: `dist/IntellectReader`
- **Mac**: `dist/IntellectReader`

## 🏗️ Project Structure

```
IntellectReader/
├── backend/
│   ├── controllers/
│   │   └── reader_controller.py
│   ├── models/
│   │   ├── database.py
│   │   ├── engine.py
│   │   ├── search_query.py
│   │   └── search_result.py
│   ├── plugins/
│   │   ├── base_plugin.py
│   │   ├── plugin_manager.py
│   │   └── wikipedia_plugin.py
│   └── processors/
│       ├── base_processor.py
│       ├── detailed_processor.py
│       └── short_summary.py
├── frontend/
│   ├── fonts/
│   │   ├── PressStart2P-Regular.ttf
│   │   └── OFL.txt
│   ├── index.html
│   ├── script.js
│   ├── styles.css
│   └── app_icon.png
├── intellectreader.py
├── server.py
├── build_exe.py
├── IntellectReader.spec
├── requirements.txt
├── app_icon.ico
└── intellectreader.db
```

## 🎮 Usage

### Searching for Information

1. Open the **"🔍 Search"** tab
2. Enter a keyword or query (e.g. “OOP principles”, “Python functions”)
3. Choose a mode: **Brief** or **Detailed**
4. Click **"Search"**
5. Results will appear below — you can save any article to favorites

### Working with Favorites

- **Add**: After searching, click **"💾 Save to Favorites"** and choose a category
- **View**: Open the **"🔖 Favorites"** tab
- **Filter**: Use the category filter
- **Delete**: Click the delete icon next to the desired article

### Search History

- All searches are saved automatically
- View them under the **"📜 History"** tab
- Click on any previous query to reload it
- Option to clear history

### Analytics

Click the **"📈"** button in the header to view usage stats:

- Number of saved articles
- Total search queries
- Category breakdown

## 🛠️ Technologies

- **Backend**:

  - Python 3.8+
  - Flask — web server and API
  - SQLite — local database
  - BeautifulSoup4 — HTML parsing
  - Requests — HTTP requests

- **Frontend**:

  - HTML5, CSS3, JavaScript
  - Pixel-art retro design
  - Local fonts (Press Start 2P)

- **Desktop**:

  - PyQt6 — GUI framework
  - PyQt6-WebEngine — embedded web browser

- **Build**:

  - PyInstaller — executable builder

## 📝 Configuration

### Server Port

Default port: **9090**.
If the port is already in use, the app will display a warning.

### Database

The SQLite database (`intellectreader.db`) is created automatically:

- When running from source — in the project root
- When running the executable — next to the `.exe` file

## 🔌 Plugin System

The app supports plugins to extend its data sources.
By default, it includes:

- **Wikipedia Plugin** — search in Wikipedia

### Creating Your Own Plugin

Create a class that inherits from `BasePlugin`:

```python
from backend.plugins.base_plugin import BasePlugin

class MyPlugin(BasePlugin):
    name = "MyPlugin"
    description = "Plugin description"

    def search(self, keyword: str) -> Optional[str]:
        # Your search logic
        # Must return a URL or None
        pass
```

Then register it in `PluginManager`.

## 🐛 Troubleshooting

### Port 9090 Already in Use

- Close the other application using that port
- Or change the `PORT` variable in `intellectreader.py`

### Fonts Not Loading

Make sure the `frontend/fonts` folder contains `PressStart2P-Regular.ttf`

### Build Errors

- Verify dependencies: `pip install -r requirements.txt`
- Ensure PyInstaller is installed: `pip install pyinstaller`
- Check that all required files exist

### Database Not Created

- Ensure write permissions in the app directory
- Verify that SQLite is available

## 📄 License

See `frontend/fonts/OFL.txt` for the **Press Start 2P** font license.

## 🤝 Contributing

Contributions are welcome!
Feel free to open issues or submit pull requests.

## 📞 Support

If you encounter issues, open an issue in the project repository.

---

**Made with ❤️ for a smarter and more comfortable reading experience**

---
