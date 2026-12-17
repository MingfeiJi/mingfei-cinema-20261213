CXX = clang++
FLAGS = -std=c++17 -O3 -fobjc-arc -framework Metal -framework Foundation

all: .build/lens .build/title.raw

.build/lens: Render.mm Film.hpp Probe.hpp Scene.h Assembly.hpp Ice.hpp
	mkdir -p .build
	$(CXX) $(FLAGS) Render.mm -o $@

.build/title.raw: titles.py
	mkdir -p .build
	python3 titles.py
