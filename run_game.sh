#!/bin/bash
cd "$(dirname "$0")"
echo "🚀 Starting Infinite Imposter..."
pip3 install -r requirements.txt
python3 game.py