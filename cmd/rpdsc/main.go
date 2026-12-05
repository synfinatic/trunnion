// SPDX-License-Identifier: GPL-3.0-or-later

// Command rpdsc is the RP-DSC firmware for the Raspberry Pi Pico 2 W.
//
// Build with TinyGo: make build (or: tinygo build -target=pico2-w ./cmd/rpdsc)
package main

import (
	"time"
)

func main() {
	// Give USB CDC a moment to enumerate so early log lines are not lost.
	time.Sleep(2 * time.Second)
	println("rpdsc: starting")

	for {
		println("rpdsc: alive")
		time.Sleep(5 * time.Second)
	}
}
