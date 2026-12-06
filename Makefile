# PTS security notes site + starter-files repo.
# Pages publishes /docs from main. Override SITE_OUT=site/public when iterating in the workspace copy.
PYTHON ?= python3
BASE_URL ?= https://agents.paxtechnologyservices.com
SITE_OUT ?= docs
PORT ?= 8765
SERVE_ROOT := /tmp/pts-site-serve
LIVE ?= https://agents.paxtechnologyservices.com

.PHONY: build serve lint lint-html lint-css lint-js links lighthouse axe uptime qa clean test-tools test-mcp-server test-site-tools

build:
	SITE_OUT=$(SITE_OUT) BASE_URL=$(BASE_URL) $(PYTHON) site/build.py

serve: build
	rm -rf $(SERVE_ROOT)
	mkdir -p $(SERVE_ROOT)
	cp -a $(SITE_OUT)/. $(SERVE_ROOT)/
	@echo "Serving http://127.0.0.1:$(PORT)/"
	$(PYTHON) -m http.server $(PORT) --bind 127.0.0.1 --directory $(SERVE_ROOT)

lint: lint-html lint-css lint-js

lint-html:
	npx --no-install html-validate "$(SITE_OUT)/**/*.html"

lint-css:
	npx --no-install stylelint "site/static/css/**/*.css"

lint-js:
	npx --no-install eslint "site/static/js/**/*.js"

links:
	npx --no-install linkinator "http://127.0.0.1:$(PORT)/" --recurse --silent --skip "https://x.com"

lighthouse:
	npx --no-install lighthouse "http://127.0.0.1:$(PORT)/" --only-categories=performance,accessibility,best-practices,seo --chrome-flags="--headless --no-sandbox --disable-gpu" --preset=desktop --budget-path=lighthouse-budget.json --output=json --output-path=/tmp/lh-budget.json --quiet
	$(PYTHON) scripts/read-lighthouse.py /tmp/lh-budget.json

axe:
	npx --no-install @axe-core/cli "http://127.0.0.1:$(PORT)/" --timeout 30000 --exit

uptime:
	LIVE=$(LIVE) ./scripts/uptime-check.sh

qa: build lint
	@echo "Start 'make serve' in another shell, then run: make links lighthouse axe"

clean:
	rm -rf site/public

test-tools:
	cd tools && $(PYTHON) -m unittest discover -s tests

test-mcp-server:
	cd mcp-server && $(PYTHON) -m unittest discover -s tests -t .

test-site-tools:
	node --test tests/tools/*.test.mjs
	$(PYTHON) -m unittest discover -s tests/tools -p "test_*.py"
