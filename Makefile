SHELL := /bin/bash

pdf: cv.tex cv.bib
	pdflatex cv.tex
	bibtex cv
	pdflatex cv.tex

pdfpro: cvpro.tex cv.bib
	pdflatex cvpro.tex
	bibtex cvpro
	pdflatex cvpro.tex

html: cv.bib
	python3 convert.py html

cv.tex: cv.json
	python3 convert.py pdf

cvpro.tex: cv.json
	python3 convert.py pdfpro

cv.bib:
	python3 convert.py bib

clean:
	rm -f cv*.{4tc,aux,bbl,blg,log,out,tmp,xref,tex,bib}
