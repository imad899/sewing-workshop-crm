# 🧵 Sewing Workshop CRM

A complete Customer Relationship Management (CRM) desktop application for tailoring and clothes sewing workshops.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![PyQt5](https://img.shields.io/badge/PyQt5-5.15+-green.svg)
![SQLite](https://img.shields.io/badge/SQLite-3-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Features

- **👥 Customer Management** - Add, edit, delete, and search customers
- **📏 Body Measurements** - Track detailed measurements for each customer
- **📋 Order Management** - Create and manage clothing orders with status tracking
- **💳 Payment Tracking** - Record payments and track balances
- **📊 Dashboard** - Overview of business statistics and recent activity

## 🖥️ Screenshots

*Dashboard view showing business statistics and quick actions*

## 🚀 Quick Start

### Option 1: Run from Source

1. **Clone or download the project**
   ```bash
   cd sewing_crm
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python main.py
   ```

### Option 2: Run Executable (Windows/Linux/macOS)

Download the pre-built executable from the [Releases](releases/) page and run it directly.

## 📁 Project Structure

```
sewing_crm/
├── main.py              # Application entry point
├── database.py          # Database connection & schema
├── models.py            # Data models (CRUD operations)
├── utils.py             # Helper functions & validators
├── ui_main.py           # Main window with dashboard
├── ui_customers.py      # Customer management UI
├── ui_orders.py         # Order management UI
├── ui_measurements.py   # Measurements UI
├── ui_payments.py       # Payment management UI
├── sample_data.py       # Sample data generator
├── requirements.txt     # Python dependencies
├── sewing_crm.spec      # PyInstaller build spec
├── assets/
│   └── icon.png         # Application icon
└── build_scripts/
    ├── build_windows.bat
    ├── build_linux.sh
    └── build_macos.sh
```

## 🗄️ Database Schema

The application uses SQLite with the following tables:

| Table | Description |
|-------|-------------|
| `customers` | Customer information (name, phone, email, address) |
| `measurements` | Body measurements linked to customers |
| `orders` | Clothing orders with status, pricing, dates |
| `payments` | Payment records linked to orders |

### Entity Relationship

```
customers (1) ──── (1) measurements
    │
    └──── (N) orders (1) ──── (N) payments
```

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `F5` | Refresh all data |
| `Ctrl+1` | Go to Dashboard |
| `Ctrl+2` | Go to Customers |
| `Ctrl+3` | Go to Orders |
| `Ctrl+Q` | Exit application |

## 🔧 Building from Source

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Install Build Dependencies

```bash
pip install -r requirements.txt
```

### Build Executable

**Windows:**
```bash
build_scripts\build_windows.bat
```

**Linux:**
```bash
chmod +x build_scripts/build_linux.sh
./build_scripts/build_linux.sh
```

**macOS:**
```bash
chmod +x build_scripts/build_macos.sh
./build_scripts/build_macos.sh
```

The executable will be created in the `dist/` folder.

## 📦 Distribution

After building, you'll find:

- **Windows:** `dist/Sewing Workshop CRM.exe`
- **Linux:** `dist/Sewing Workshop CRM` (AppImage available)
- **macOS:** `dist/Sewing Workshop CRM.app`

### Creating Installers

**Windows (Inno Setup):**
1. Install [Inno Setup](https://jrsoftware.org/isinfo.php)
2. Open `installer_windows.iss` in Inno Setup
3. Compile to create the installer

**Linux (AppImage):**
```bash
./build_scripts/create_appimage.sh
```

## 🛠️ Development

### Adding Sample Data

To populate the database with sample data for testing:

```bash
python sample_data.py
```

This adds:
- 10 sample customers
- 10 body measurements
- 10 orders with various statuses
- 14 payment records

### Database Location

- **Development:** `./sewing_workshop_crm.db` (in project folder)
- **Windows:** `%APPDATA%\Sewing Workshop CRM\sewing_workshop_crm.db`
- **macOS:** `~/Library/Application Support/Sewing Workshop CRM/sewing_workshop_crm.db`
- **Linux:** `~/.sewing_workshop_crm/sewing_workshop_crm.db`

## 🐛 Troubleshooting

### Application won't start
- Ensure Python 3.8+ is installed
- Run `pip install -r requirements.txt`
- Check for error messages in the terminal

### Database errors
- Delete the database file to reset
- Run `python sample_data.py` to add test data

### Missing icons/styling on Linux
- Install Qt5 dependencies: `sudo apt install python3-pyqt5`

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For support, please open an issue on the project repository.

---

Made with ❤️ for tailors and sewing workshops everywhere.
