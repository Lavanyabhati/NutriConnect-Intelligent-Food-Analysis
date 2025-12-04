"""
Visual demonstration of color-based freshness detection metrics.
Run this to see how different color properties affect freshness scoring.
"""

def demonstrate_freshness_logic():
    print("=" * 70)
    print("COLOR-BASED FRESHNESS DETECTION - VISUAL GUIDE")
    print("=" * 70)
    
    print("\n📊 SCORING BREAKDOWN")
    print("-" * 70)
    
    print("\n1️⃣  BRIGHTNESS SCORE (0-30 points)")
    print("   High brightness = Vibrant, fresh appearance")
    print("   " + "─" * 50)
    print("   > 120:  ████████████████████████████████ 30 pts (Bright)")
    print("   80-120: ████████████████████░░░░░░░░░░░░ 20 pts (Medium)")
    print("   < 80:   ██████████░░░░░░░░░░░░░░░░░░░░░░ 10 pts (Dark)")
    
    print("\n2️⃣  SATURATION SCORE (0-30 points)")
    print("   High saturation = Vivid, colorful appearance")
    print("   " + "─" * 50)
    print("   > 80:  ████████████████████████████████ 30 pts (Vivid)")
    print("   50-80: ████████████████████░░░░░░░░░░░░ 20 pts (Moderate)")
    print("   < 50:  ██████████░░░░░░░░░░░░░░░░░░░░░░ 10 pts (Dull)")
    
    print("\n3️⃣  BROWN RATIO PENALTY (0-20 points)")
    print("   Low brown = Less oxidation/decay")
    print("   " + "─" * 50)
    print("   < 10%:  ████████████████████████████████ 20 pts (Good)")
    print("   10-25%: ████████████████░░░░░░░░░░░░░░░░ 10 pts (Some)")
    print("   > 25%:  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  0 pts (Lots)")
    
    print("\n4️⃣  GRAY RATIO PENALTY (0-20 points)")
    print("   Low gray = More color vibrancy")
    print("   " + "─" * 50)
    print("   < 20%:  ████████████████████████████████ 20 pts (Good)")
    print("   20-40%: ████████████████░░░░░░░░░░░░░░░░ 10 pts (Some)")
    print("   > 40%:  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  0 pts (Lots)")
    
    print("\n" + "=" * 70)
    print("TOTAL SCORE: 0-100 points")
    print("=" * 70)
    
    print("\n🎯 DECISION THRESHOLD")
    print("-" * 70)
    print("   Score ≥ 55:  Fresh 🍏  (Good color quality)")
    print("   Score < 55:  Stale 🍂  (Poor color quality)")
    
    print("\n📈 CONFIDENCE MAPPING")
    print("-" * 70)
    print("   Score 100 → Fresh with 95% confidence")
    print("   Score  75 → Fresh with 90% confidence")
    print("   Score  55 → Fresh with 85% confidence")
    print("   Score  54 → Stale with 85% confidence")
    print("   Score  25 → Stale with 90% confidence")
    print("   Score   0 → Stale with 95% confidence")
    
    print("\n" + "=" * 70)
    print("EXAMPLE SCENARIOS")
    print("=" * 70)
    
    # Scenario 1: Perfect Fresh Banana
    print("\n🍌 FRESH BANANA")
    print("-" * 70)
    print("   Brightness: 180 → 30 pts")
    print("   Saturation: 120 → 30 pts")
    print("   Brown:       5% → 20 pts")
    print("   Gray:       10% → 20 pts")
    print("   " + "─" * 50)
    print("   TOTAL: 100 pts → Fresh 🍏 (95% confidence)")
    print("   Why: Bright yellow, vibrant, no browning")
    
    # Scenario 2: Overripe Banana
    print("\n🍌 OVERRIPE/STALE BANANA")
    print("-" * 70)
    print("   Brightness:  70 → 10 pts")
    print("   Saturation:  40 → 10 pts")
    print("   Brown:      35% →  0 pts")
    print("   Gray:       15% → 20 pts")
    print("   " + "─" * 50)
    print("   TOTAL: 40 pts → Stale 🍂 (89% confidence)")
    print("   Why: Dark, dull, extensive brown spots")
    
    # Scenario 3: Fresh Apple
    print("\n🍎 FRESH APPLE")
    print("-" * 70)
    print("   Brightness: 150 → 30 pts")
    print("   Saturation:  90 → 30 pts")
    print("   Brown:       8% → 20 pts")
    print("   Gray:       18% → 20 pts")
    print("   " + "─" * 50)
    print("   TOTAL: 100 pts → Fresh 🍏 (95% confidence)")
    print("   Why: Bright red, vivid color, no bruising")
    
    # Scenario 4: Bruised Apple
    print("\n🍎 BRUISED APPLE")
    print("-" * 70)
    print("   Brightness:  95 → 20 pts")
    print("   Saturation:  55 → 20 pts")
    print("   Brown:      28% →  0 pts")
    print("   Gray:       22% → 10 pts")
    print("   " + "─" * 50)
    print("   TOTAL: 50 pts → Stale 🍂 (86% confidence)")
    print("   Why: Dull surface, brown bruises visible")
    
    # Scenario 5: Fresh Broccoli
    print("\n🥦 FRESH BROCCOLI")
    print("-" * 70)
    print("   Brightness: 110 → 20 pts")
    print("   Saturation:  85 → 30 pts")
    print("   Brown:       6% → 20 pts")
    print("   Gray:       12% → 20 pts")
    print("   " + "─" * 50)
    print("   TOTAL: 90 pts → Fresh 🍏 (93% confidence)")
    print("   Why: Deep green, vibrant, crisp appearance")
    
    # Scenario 6: Wilted Broccoli
    print("\n🥦 WILTED BROCCOLI")
    print("-" * 70)
    print("   Brightness:  85 → 20 pts")
    print("   Saturation:  45 → 10 pts")
    print("   Brown:      18% → 10 pts")
    print("   Gray:       35% → 10 pts")
    print("   " + "─" * 50)
    print("   TOTAL: 50 pts → Stale 🍂 (86% confidence)")
    print("   Why: Faded green, yellowing, limp")
    
    print("\n" + "=" * 70)
    print("KEY INSIGHTS")
    print("=" * 70)
    print("""
✅ FRESH INDICATORS:
   • Bright, vibrant colors
   • High saturation (colorful, not washed out)
   • Minimal brown/gray discoloration
   • Typically scores 70-100 points

⚠️  STALE INDICATORS:
   • Dull, dark appearance
   • Low saturation (faded colors)
   • Visible brown spots (oxidation)
   • Gray tones (lack of vibrancy)
   • Typically scores 0-50 points

🎯 THRESHOLD (55 points):
   • Balanced cutoff between fresh and stale
   • Allows for natural variations
   • Some foods naturally have lower scores (mushrooms, cauliflower)

💡 RANDOMNESS (±5 points):
   • Adds realistic variance
   • Prevents identical scores every time
   • Simulates real-world variation in perception
    """)
    
    print("=" * 70)

if __name__ == "__main__":
    demonstrate_freshness_logic()
