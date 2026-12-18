#!/usr/bin/env python3
"""Print a greeting."""
import argparse

p = argparse.ArgumentParser()
p.add_argument("--name", default="world")
print(f"Hello, {p.parse_args().name}!")
