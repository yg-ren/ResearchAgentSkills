SPECTROFORM ?= $(HOME)/software/spectroform
SRC := $(SPECTROFORM)/src/twopt_variational/src
BUILD := $(SPECTROFORM)/build/twopt_variational/src

# Match the local TWOPT build and its dependency prefix.
ifeq ($(shell uname -s),Darwin)
  CXX := /usr/bin/clang++
  OMP := -Xpreprocessor -fopenmp
  OMP_LINK := -lomp
  COMPAT := -D_LIBCPP_ENABLE_CXX17_REMOVED_FEATURES -D_LIBCPP_ENABLE_CXX17_REMOVED_UNARY_BINARY_FUNCTION -D_LIBCPP_ENABLE_CXX17_REMOVED_RANDOM_SHUFFLE
else
  CXX := g++
  OMP := -fopenmp
  OMP_LINK := -fopenmp
endif
ifdef SPECTROFORM_DEPS
  EXTRA_INC := -I$(SPECTROFORM_DEPS)/include -I$(SPECTROFORM_DEPS)/include/libxml2
  EXTRA_LIB := -L$(SPECTROFORM_DEPS)/lib -Wl,-rpath,$(SPECTROFORM_DEPS)/lib
endif
CXXFLAGS := -O2 -std=c++20 $(OMP) $(COMPAT) $(EXTRA_INC) \
  -DUSE_COLOUR -DUSE_EIGEN -I$(SRC) -I/usr/include/libxml2 \
  -I$(SPECTROFORM)/src/eigen -I$(SPECTROFORM)/install/adat/include \
  -I$(SPECTROFORM)/install/fitting_lib/include \
  -I$(SPECTROFORM)/install/timeslice_fitting_lib/include \
  -I$(SPECTROFORM)/install/plot_lib/include

OBJECTS := \
  $(BUILD)/prep_corrs.o $(BUILD)/linear_algebra.o $(BUILD)/fit_t0.o \
  $(BUILD)/multi_t0.o $(BUILD)/timeslice_fitting.o \
  $(BUILD)/tools/file_tools.o $(BUILD)/tools/db_tools.o $(BUILD)/tools/ensem_tools.o \
  $(BUILD)/corr_readers/corr_reader.o $(BUILD)/corr_readers/corr_reader_factory.o \
  $(BUILD)/corr_readers/redstar_reader.o $(BUILD)/corr_readers/redstarSUN_reader.o \
  $(BUILD)/corr_readers/redstarClass_reader.o

LDFLAGS := $(EXTRA_LIB) $(OMP_LINK) -L$(SPECTROFORM)/install/adat/lib \
  -L$(SPECTROFORM)/install/plot_lib/lib -L$(SPECTROFORM)/install/fitting_lib/lib \
  -L$(SPECTROFORM)/install/timeslice_fitting_lib/lib
LIBS := -lplot -lfitting -ltimeslicefitting -ladat -lfiledb -lfilehash \
  -lXPathReader -lxmlWriter -lMinuit2Base -lxml2 -lgmpxx -lgmp \
  -lplot -lfitting -ltimeslicefitting

all: config_matrix_diagnostics operator_subset_diagnostics

config_matrix_diagnostics: config_matrix_diagnostics.cc $(OBJECTS)
	$(CXX) $(CXXFLAGS) $< $(OBJECTS) $(LDFLAGS) $(LIBS) -o $@

operator_subset_diagnostics: operator_subset_diagnostics.cc $(OBJECTS)
	$(CXX) $(CXXFLAGS) $< $(OBJECTS) $(LDFLAGS) $(LIBS) -o $@

.PHONY: clean
clean:
	rm -f config_matrix_diagnostics operator_subset_diagnostics
