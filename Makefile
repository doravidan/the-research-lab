QUEUE ?= research-lab/queue.json
PYTHON ?= python3

.PHONY: add run council decide status clean test help

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

add: ## Add an item (TITLE="..." SURFACE="..." HYPOTHESIS="..." EVAL="...")
	$(PYTHON) scripts/research_lab_add.py --title "$(TITLE)" --surface "$(SURFACE)" --hypothesis "$(HYPOTHESIS)" --eval "$(EVAL)" --queue $(QUEUE)

run: ## Run the research loop
	$(PYTHON) scripts/research_lab_loop.py --queue $(QUEUE)

council: ## Run council evaluation
	$(PYTHON) scripts/research_lab_council.py --queue $(QUEUE)

decide: ## Run decision step (ID="..." DECISION="keep|discard|archive" NOTE="...")
	$(PYTHON) scripts/research_lab_decide.py --id "$(ID)" --decision "$(DECISION)" --note "$(NOTE)" --queue $(QUEUE)

status: ## Show queue status
	@$(PYTHON) -c "import json,sys; \
		q=json.load(open('$(QUEUE)')); \
		items=q.get('items',[]); \
		counts={}; \
		[counts.__setitem__(i['status'], counts.get(i['status'],0)+1) for i in items]; \
		print(f'Queue: {len(items)} items'); \
		[print(f'  {k}: {v}') for k,v in sorted(counts.items())]"

clean: ## Archive completed items
	bash scripts/research_lab_cleanup.sh $(QUEUE)

test: ## Run smoke test
	@echo "Running smoke test..."; \
	TMP=$$(mktemp -d); \
	cp research-lab/queue.example.json $$TMP/queue.json; \
	$(PYTHON) scripts/research_lab_add.py --title "Smoke test" --surface "test" --hypothesis "It works" --eval "The item reaches a resolvable state" --queue $$TMP/queue.json; \
	$(PYTHON) scripts/research_lab_loop.py --queue $$TMP/queue.json; \
	ID=$$($(PYTHON) -c "import json; d=json.load(open('$$TMP/queue.json')); print(d['items'][-1]['id'])"); \
	$(PYTHON) scripts/research_lab_council.py --queue $$TMP/queue.json --item $$ID; \
	$(PYTHON) scripts/research_lab_decide.py --id $$ID --decision keep --note "Smoke test completed" --queue $$TMP/queue.json; \
	bash scripts/research_lab_cleanup.sh $$TMP/queue.json; \
	echo "Smoke test passed."; \
	rm -rf $$TMP
