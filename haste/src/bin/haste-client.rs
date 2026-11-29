use haste::service::{Config, coordinator};
use std::io::{self, IsTerminal};

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error + Send + Sync>> {
    coordinator::run(Config::from_env()?, shutdown()).await
}

async fn shutdown() {
    // In a terminal, leave Ctrl+C to the OS so it can also interrupt a stuck drain.
    let interrupt = async {
        if io::stdin().is_terminal() || io::stdout().is_terminal() || io::stderr().is_terminal() {
            std::future::pending::<()>().await;
        }
        let _ = tokio::signal::ctrl_c().await;
    };
    #[cfg(unix)]
    {
        if let Ok(mut term) =
            tokio::signal::unix::signal(tokio::signal::unix::SignalKind::terminate())
        {
            tokio::select! {
                _ = interrupt => {},
                _ = term.recv() => {},
            }
            return;
        }
    }
    interrupt.await;
}
