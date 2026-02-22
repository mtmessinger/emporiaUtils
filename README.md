# emporiaUtils

A small script that reports the previous day's energy usage by circuit from an [Emporia Energy](https://www.emporiaenergy.com/) monitor, built on the excellent [PyEmVue](https://github.com/magico13/PyEmVue).

## Setup

```bash
pip install -r requirements.txt
cp .env.sample .env
# edit .env with your Emporia credentials and monitor name
```

## Usage

```bash
python get_usage.py
```

Output shows circuits that exceeded the configured thresholds, sorted by usage.

## Automated daily email

I run this as a cron job each morning to send the text to my email - a million ways to accomplish it

```
0 7 * * * cd /path/to/emporiaUtils && python get_usage.py | <how you send email>
```
