cd /home/claude/cz && g++ -O3 -march=native -ffast-math -fno-finite-math-only -std=c++17 -shared -fPIC -pthread rt.cpp -o rt.so 2>&1 | grep -E "error" | head -20
