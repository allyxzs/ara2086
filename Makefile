.PHONY: build test demo grafico serve assets check clean
build:
	python3 -m compileall -q src
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara2086 demo
grafico:
	./bin/ara2086 grafico assets/grafico.svg
serve:
	./bin/ara2086 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara2086 grafico /tmp/ara2086-grafico-check.svg
	diff assets/grafico.svg /tmp/ara2086-grafico-check.svg
	./bin/ara2086 demo > /dev/null
	./bin/ara2086 notebook exemplo/registros.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
