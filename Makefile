# PTS security notes site + starter-files repo.
# Pages publishes /docs from main. Override SITE_OUT=site/public when iterating in the workspace copy.
PYTHON ?= python3
BASE_URL ?= https://paxtechnologyservices.github.io/agent-blast-radius
SITE_OUT ?= docs
PORT ?= 8765
SERVE_ROOT := /tmp/pts-site-serve
LIVE ?= https://paxtechnologyservices.github.io/agent-blast-radius

.PHONY: build serve lint lint-html lint-css lint-js links lighthouse axe uptime qa clean

build:
	SITE_OUT=$(SITE_OUT) BASE_URL=$(BASE_URL) $(PYTHON) site/build.py

serve: build
	rm -rf $(SERVE_ROOT)
	mkdir -p $(SERVE_ROOT)/agent-blast-radius
	cp -a $(SITE_OUT)/. $(SERVE_ROOT)/agent-blast-radius/
	@echo "Serving http://127.0.0.1:$(PORT)/agent-blast-radius/"
	$(PYTHON) -m http.server $(PORT) --bind 127.0.0.1 --directory $(SERVE_ROOT)

lint: lint-html lint-css lint-js

lint-html:
	npx --no-install html-validate "$(SITE_OUT)/**/*.html"

lint-css:
	npx --no-install stylelint "site/static/css/**/*.css"

lint-js:
	npx --no-install eslint "site/static/js/**/*.js"

links:
	npx --no-install linkinator "http://127.0.0.1:$(PORT)/agent-blast-radius/" --recurse --silent --skip "https://x.com"

lighthouse:
	npx --no-install lighthouse "http://127.0.0.1:$(PORT)/agent-blast-radius/" --only-categories=performance,accessibility,best-practices,seo --chrome-flags="--headless --no-sandbox --disable-gpu" --preset=desktop --budget-path=lighthouse-budget.json --output=json --output-path=/tmp/lh-budget.json --quiet
	$(PYTHON) scripts/read-lighthouse.py /tmp/lh-budget.json

axe:
	npx --no-install @axe-core/cli "http://127.0.0.1:$(PORT)/agent-blast-radius/" --timeout 30000 --exit

uptime:
	LIVE=$(LIVE) ./scripts/uptime-check.sh

qa: build lint
	@echo "Start 'make serve' in another shell, then run: make links lighthouse axe"

clean:
	rm -rf site/public
