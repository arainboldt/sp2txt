#!/bin/bash
# Service management helper script for sp2txt

SERVICE_NAME="sp2txt.service"

case "$1" in
    install)
        "$(dirname "$0")/install-service.sh"
        ;;
    start)
        systemctl --user start "$SERVICE_NAME"
        echo "Service started"
        ;;
    stop)
        systemctl --user stop "$SERVICE_NAME"
        echo "Service stopped"
        ;;
    restart)
        systemctl --user restart "$SERVICE_NAME"
        echo "Service restarted"
        ;;
    status)
        systemctl --user status "$SERVICE_NAME"
        ;;
    logs)
        journalctl --user -u "$SERVICE_NAME" -f
        ;;
    enable)
        systemctl --user enable "$SERVICE_NAME"
        echo "Service enabled (will start on login)"
        ;;
    disable)
        systemctl --user disable "$SERVICE_NAME"
        echo "Service disabled"
        ;;
    uninstall)
        systemctl --user stop "$SERVICE_NAME" 2>/dev/null || true
        systemctl --user disable "$SERVICE_NAME" 2>/dev/null || true
        rm -f "$HOME/.config/systemd/user/$SERVICE_NAME"
        systemctl --user daemon-reload
        echo "Service uninstalled"
        ;;
    *)
        echo "Usage: $0 {install|start|stop|restart|status|logs|enable|disable|uninstall}"
        echo ""
        echo "Commands:"
        echo "  install    - Install and enable the service"
        echo "  start     - Start the service"
        echo "  stop      - Stop the service"
        echo "  restart   - Restart the service"
        echo "  status    - Show service status"
        echo "  logs      - Follow service logs"
        echo "  enable    - Enable service to start on login"
        echo "  disable   - Disable service from starting on login"
        echo "  uninstall - Remove the service"
        exit 1
        ;;
esac

