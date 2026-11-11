PY ?= python

test lint types gates all:
	$(PY) tools/run.py $@
