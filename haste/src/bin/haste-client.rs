use haste::service::{Config, coordinator};
use std::io::{self, IsTerminal};
use std::num::NonZeroUsize;

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error + Send + Sync>> {
    let mut args = std::env::args_os().skip(1);
    let mut token = None;
    let mut threads = None;
    let mut rate_limit = None;
    while let Some(arg) = args.next() {
        if arg == "-token" {
            let value = args.next().ok_or("-token requires a value")?;
            token = Some(
                value
                    .into_string()
                    .map_err(|_| "-token must be valid UTF-8")?,
            );
        } else if arg == "-threads" {
            let value = args.next().ok_or("-threads requires a positive integer")?;
            threads = Some(
                value
                    .to_str()
                    .and_then(|s| s.parse::<NonZeroUsize>().ok())
                    .ok_or("-threads requires a positive integer")?,
            );
        } else if arg == "-rate_limit" {
            let value = args.next().ok_or("-rate_limit requires a value in Mbps")?;
            rate_limit = Some(
                value
                    .into_string()
                    .map_err(|_| "-rate_limit must be valid UTF-8")?,
            );
        }
    }
    let config = Config::from_env_with_limits(threads, rate_limit.as_deref())?;
    coordinator::run_with_token(config, token, shutdown()).await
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
