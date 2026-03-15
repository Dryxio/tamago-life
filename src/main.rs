mod app;
mod history;
mod model;
mod new_session;
mod session;
mod tmux;
mod ui;
mod view_ui;

use std::io;
use std::time::{Duration, Instant};

use crossterm::{
    event::{self, Event},
    execute,
    terminal::{disable_raw_mode, enable_raw_mode, EnterAlternateScreen, LeaveAlternateScreen},
};
use ratatui::prelude::CrosstermBackend;
use ratatui::Terminal;

use app::{App, ViewMode};

fn main() -> io::Result<()> {
    let args: Vec<String> = std::env::args().collect();
    let cmd = args.get(1).map(|s| s.as_str());

    match cmd {
        Some("new") => {
            let result = new_session::run_new_session_form()?;
            if let Some(name) = result {
                tmux::switch_to_session(&name);
            }
            return Ok(());
        }
        Some("launch") => {
            let name_only = args.iter().any(|a| a == "--name-only");
            let (default_name, cwd) = tmux::default_new_session_info();
            match tmux::create_session(&default_name, &cwd) {
                Ok(name) => {
                    if name_only {
                        print!("{name}");
                    } else {
                        tmux::switch_to_session(&name);
                        eprintln!("Session: {name}");
                    }
                }
                Err(e) => {
                    eprintln!("Error: {e}");
                    std::process::exit(1);
                }
            }
            return Ok(());
        }
        Some("resume") => {
            // Interactive resume picker from history
            let result = history::run_resume_picker()?;
            if let Some((session_id, name)) = result {
                match tmux::resume_session(&session_id, Some(&name)) {
                    Ok(sess) => {
                        tmux::switch_to_session(&sess);
                        eprintln!("Resumed in session: {sess}");
                    }
                    Err(e) => {
                        eprintln!("Error: {e}");
                        std::process::exit(1);
                    }
                }
            }
            return Ok(());
        }
        Some("--resume") => {
            let session_id = match args.get(2) {
                Some(id) => id,
                None => {
                    eprintln!("Usage: kodama --resume <session-id> [--name <name>] [--no-attach]");
                    std::process::exit(1);
                }
            };
            let name = args.iter().position(|a| a == "--name")
                .and_then(|i| args.get(i + 1))
                .map(|s| s.as_str());
            let no_attach = args.iter().any(|a| a == "--no-attach");
            match tmux::resume_session(session_id, name) {
                Ok(sess) => {
                    if !no_attach {
                        tmux::switch_to_session(&sess);
                    }
                    eprintln!("Resumed in session: {sess}");
                }
                Err(e) => {
                    eprintln!("Error: {e}");
                    std::process::exit(1);
                }
            }
            return Ok(());
        }
        Some("next") => {
            let mut app = App::new();
            app.refresh();
            if let Some(session) = app.sessions.iter().find(|s| s.status == session::SessionStatus::Input) {
                if let Some(name) = &session.tmux_session {
                    tmux::switch_to_session(name);
                }
            }
            return Ok(());
        }
        Some("--json") => {
            let mut app = App::new();
            app.refresh();
            println!("{}", app.to_json());
            return Ok(());
        }
        Some("view") | Some("grove") => {
            // Fall through to TUI with grove mode
        }
        _ => {}
    }

    let start_mode = if cmd == Some("view") || cmd == Some("grove") {
        ViewMode::Grove
    } else {
        ViewMode::Table
    };

    // Default: TUI dashboard
    enable_raw_mode()?;
    let mut stdout = io::stdout();
    execute!(stdout, EnterAlternateScreen)?;
    let backend = CrosstermBackend::new(stdout);
    let mut terminal = Terminal::new(backend)?;

    let result = run_app(&mut terminal, start_mode);

    disable_raw_mode()?;
    execute!(terminal.backend_mut(), LeaveAlternateScreen)?;
    terminal.show_cursor()?;

    if let Err(e) = result {
        eprintln!("Error: {e}");
    }

    Ok(())
}

fn run_app(terminal: &mut Terminal<CrosstermBackend<io::Stdout>>, start_mode: ViewMode) -> io::Result<()> {
    let mut app = App::new();
    app.view_mode = start_mode;
    app.refresh();

    let refresh_interval = Duration::from_secs(2);
    let mut last_refresh = Instant::now();

    loop {
        if app.view_mode == ViewMode::Grove {
            view_ui::resolve_zoom(&mut app);
        }
        terminal.draw(|f| {
            match app.view_mode {
                ViewMode::Table => ui::render(f, &app),
                ViewMode::Grove => view_ui::render(f, &app),
            }
        })?;

        app.advance_tick();

        if event::poll(Duration::from_millis(200))? {
            if let Event::Key(key) = event::read()? {
                app.handle_key(key);
            }
        }

        if app.should_quit {
            return Ok(());
        }

        if last_refresh.elapsed() >= refresh_interval {
            app.refresh();
            last_refresh = Instant::now();
        }
    }
}
