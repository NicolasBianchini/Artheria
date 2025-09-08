// main.js - Electron Main Process
const { app, BrowserWindow, Menu, shell } = require('electron');
const path = require('path');
const { spawn } = require('child_process');

let mainWindow;
let pythonProcess;

function createWindow() {
    // Cria a janela do aplicativo
    mainWindow = new BrowserWindow({
        width: 1200,
        height: 800,
        minWidth: 800,
        minHeight: 600,
        webPreferences: {
            nodeIntegration: false,
            contextIsolation: true,
            enableRemoteModule: false,
            webSecurity: false // Para permitir acesso ao microfone
        },
        icon: path.join(__dirname, 'assets/icon.png'),
        titleBarStyle: 'hiddenInset',
        show: false
    });

    // Inicia o servidor Python Flask
    startPythonServer();

    // Carrega a aplicação
    mainWindow.loadURL('http://localhost:8080');

    // Mostra a janela quando estiver pronta
    mainWindow.once('ready-to-show', () => {
        mainWindow.show();
    });

    // Abre DevTools em desenvolvimento
    if (process.env.NODE_ENV === 'development') {
        mainWindow.webContents.openDevTools();
    }

    // Menu personalizado
    createMenu();
}

function startPythonServer() {
    // Inicia o servidor Flask em background
    const pythonPath = path.join(__dirname, 'venv/bin/python');
    const appPath = path.join(__dirname, 'app.py');
    
    pythonProcess = spawn(pythonPath, [appPath], {
        cwd: __dirname,
        stdio: 'pipe'
    });

    pythonProcess.stdout.on('data', (data) => {
        console.log(`Python: ${data}`);
    });

    pythonProcess.stderr.on('data', (data) => {
        console.error(`Python Error: ${data}`);
    });

    pythonProcess.on('close', (code) => {
        console.log(`Python process exited with code ${code}`);
    });
}

function createMenu() {
    const template = [
        {
            label: 'Aetheria',
            submenu: [
                {
                    label: 'Sobre Aetheria',
                    click: () => {
                        shell.openExternal('https://github.com/aetheria-games');
                    }
                },
                { type: 'separator' },
                {
                    label: 'Sair',
                    accelerator: 'CmdOrCtrl+Q',
                    click: () => {
                        app.quit();
                    }
                }
            ]
        },
        {
            label: 'Jogos',
            submenu: [
                {
                    label: 'Jogo do Balão',
                    click: () => {
                        mainWindow.loadURL('http://localhost:8080/balloon-game');
                    }
                },
                {
                    label: 'Travessia dos Ventos',
                    click: () => {
                        mainWindow.loadURL('http://localhost:8080/boat-game');
                    }
                },
                { type: 'separator' },
                {
                    label: 'Página Inicial',
                    click: () => {
                        mainWindow.loadURL('http://localhost:8080');
                    }
                }
            ]
        },
        {
            label: 'Desenvolvimento',
            submenu: [
                {
                    label: 'Recarregar',
                    accelerator: 'CmdOrCtrl+R',
                    click: () => {
                        mainWindow.reload();
                    }
                },
                {
                    label: 'DevTools',
                    accelerator: 'F12',
                    click: () => {
                        mainWindow.webContents.toggleDevTools();
                    }
                }
            ]
        }
    ];

    const menu = Menu.buildFromTemplate(template);
    Menu.setApplicationMenu(menu);
}

// Eventos do Electron
app.whenReady().then(createWindow);

app.on('window-all-closed', () => {
    // Encerra o processo Python
    if (pythonProcess) {
        pythonProcess.kill();
    }
    
    if (process.platform !== 'darwin') {
        app.quit();
    }
});

app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
        createWindow();
    }
});

app.on('before-quit', () => {
    // Encerra o processo Python antes de sair
    if (pythonProcess) {
        pythonProcess.kill();
    }
});

// Previne navegação para URLs externas
app.on('web-contents-created', (event, contents) => {
    contents.on('new-window', (event, navigationUrl) => {
        event.preventDefault();
        shell.openExternal(navigationUrl);
    });
});
