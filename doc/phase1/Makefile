# Makefile for report
LATEX  = pdflatex
BIBTEX = bibtex
RM     = rm -f
LTFS   = *.aux *.lof *.log *.lot *.fls *.out *.toc
DOCS   = *.dvi *.pdf
BIBS   = *.bbl *.blg
IDXS   = *.idx *.ilg *.ind *.ist
BEAM   = *.nav *.snm
OTHER  = *.acn *.acr *.glg *.glo *.gls *.brf *.lol

DIAG   = arch-overview.pdf boot-sequence.pdf eventual-consistency.pdf
BIB    = phase1.bib

all: pres

.PHONY: rept pres
rept: phase1-rept.pdf
pres: phase1-pres.pdf

# the order of the dependencies is important
phase1-rept.pdf: phase1-rept.tex $(DIAG) phase1-rept.bbl $(BIB)
	$(LATEX) $<
	$(LATEX) $<

# beamer needs three passes:
# one to generate .aux
# one to generate \tableofcontents with pausesections
# and one to correct \tableofcontents with the moved pages
# after pausesections
phase1-pres.pdf: phase1-pres.tex $(DIAG)
	$(LATEX) $<
	$(LATEX) $<
	$(LATEX) $<

%.pdf: %.svg
	inkscape -z --export-pdf=$@ --export-text-to-path $<

.PRECIOUS: %.aux
%.aux: %.tex
	$(LATEX) $<

.PRECIOUS: %.bbl
%.bbl: %.aux $(BIB)
	$(BIBTEX) $<

.PHONY: clean
clean:
	$(RM) $(LTFS) $(DOCS) $(BIBS) $(IDXS) $(BEAM) $(OTHER)

