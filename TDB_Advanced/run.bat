@echo off
title TDB Database
color 0A

echo Starting TDB Advanced Database...

if not exist "data" mkdir data

python main.py

echo Database closed.
pause