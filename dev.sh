#!/usr/bin/env bash
# ==============================================================================
# Helper Script: Local Development & Service Hub
# ==============================================================================
set -e

ACTION="${1:-up}"

open_url() {
  local target_url="$1"
  if command -v xdg-open > /dev/null 2>&1; then
    xdg-open "$target_url" > /dev/null 2>&1 &
  elif command -v sensible-browser > /dev/null 2>&1; then
    sensible-browser "$target_url" > /dev/null 2>&1 &
  elif command -v open > /dev/null 2>&1; then
    open "$target_url" > /dev/null 2>&1 &
  fi
}

case "$ACTION" in
  up|start)
    echo "🚀 Levantando servicios en Docker..."
    docker compose up -d
    echo ""
    echo "================================================================="
    echo "  SERVICIOS ACTIVOS:"
    echo "  • Streamlit:       http://localhost:8501"
    echo "  • Airflow UI:      http://localhost:8080"
    echo "  • Metabase BI:     http://localhost:3000"
    echo "  • PostgreSQL DWH:  localhost:5432"
    echo "================================================================="
    echo "🌐 Abriendo Service Hub en tu navegador..."
    sleep 1
    open_url "http://localhost:8501" || open_url "file://$(pwd)/portal.html"
    ;;
  down|stop)
    echo "🛑 Deteniendo servicios..."
    docker compose down
    ;;
  status|ps)
    docker compose ps
    ;;
  open)
    echo "🌐 Abriendo Service Hub..."
    open_url "http://localhost:8501" || open_url "file://$(pwd)/portal.html"
    ;;
  *)
    echo "Uso: ./dev.sh [up|down|status|open]"
    exit 1
    ;;
esac
