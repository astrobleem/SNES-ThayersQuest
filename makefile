# Thayer's Quest NTSC/PAL MSU-1 build.
SOURCE_DISC ?= Thayer's Quest_2.zip.001
export SOURCE_DISC
WORKERS ?= 4
PYTHON ?= python3
WLA := tools/wla-dx-9.5-svn
AS65816 := build/bin/wla-65816
ASSPC := build/bin/wla-spc700
LINK := build/bin/wlalink
ROM := build/ThayersQuest.sfc
SPCDIR := src/object/audio/spc700
SPCBIN := build/$(SPCDIR)/apucode.bin
SOURCE := $(sort $(wildcard src/core/*.65816 src/*.65816 src/text/*.65816) \
  $(foreach module,audio background brightness default dimension iterator msu1 palette script sort unit_test,$(wildcard src/object/$(module)/*.65816)) \
  $(wildcard src/object/hdma/*.65816 src/object/sprite/abstract.Sprite.65816))
SOURCE := $(filter-out src/object/hdma/logoZoom.65816 src/core/persistency.65816 src/object/background/Background.textlayer.16x16.65816,$(SOURCE))
OBJECTS := $(patsubst %.65816,build/%.o,$(SOURCE))
HEADERS := $(shell find src -type f \( -name '*.h' -o -name '*.inc' -o -name '*.registers' -o -name '*.interface' -o -name '*.inheritance' -o -name '*.opcodes' \))
ASSETS := build/menu/data.inc build/cp-ui/stamp build/cp-resources.stamp build/q-records.bin $(SPCBIN)

.PHONY: all clean game test
all: distribution/ThayersQuest.sfc

build/bin/wla-%: $(WLA)/wla-%
	install -D -m755 $< $@

$(LINK): $(WLA)/wlalink/wlalink
	install -D -m755 $< $@

$(SPCBIN): $(SPCDIR)/apucode.spc700 $(wildcard $(SPCDIR)/*.tbl) $(ASSPC) $(LINK)
	mkdir -p $(@D)
	$(ASSPC) -o $< $(@D)/apucode.spcobj
	printf '%s\n' '[objects]' '$(@D)/apucode.spcobj' > $(@D)/link.lst
	$(LINK) -sb $(@D)/link.lst $@

build/cp-resources.stamp: tools/cp_resources.py tools/q_sounds.py
	$(PYTHON) $<
	$(PYTHON) tools/q_sounds.py build/cp-sounds.bin
	touch $@

build/cp-ui/stamp: tools/cp_sprites.py
	mkdir -p $(@D)
	$(PYTHON) $< $(@D)
	touch $@

build/menu/data.inc: tools/q_overlay.py tools/cp_sprites.py build/q-records.bin
	$(PYTHON) $< $(@D)

build/q-records.bin: tools/q_campaign.py tools/weigard.py tools/illes.py tools/iscar.py
	mkdir -p build
	$(PYTHON) $< build

build/%.o: %.65816 $(HEADERS) src/main.script src/none.script $(ASSETS) $(AS65816)
	mkdir -p $(@D)
	$(AS65816) -o $< $@

$(ROM): $(OBJECTS) $(LINK) makefile
	printf '%s\n' '[objects]' $(OBJECTS) > build/link.lst
	$(LINK) -dsr build/link.lst $@

distribution/ThayersQuest.sfc: $(ROM)
	mkdir -p $(@D)
	cp $< $@

game: all
	$(PYTHON) tools/build_game.py "$$SOURCE_DISC" --rom $(ROM) --output distribution --workers $(WORKERS)

test: all
	$(PYTHON) -m unittest discover -s tests -v

clean:
	rm -rf build
