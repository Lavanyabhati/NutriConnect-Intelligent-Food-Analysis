# Test script for color-based freshness detection
import sys
import os
from freshness_predict import predict_freshness, analyze_color_features

def test_freshness_detection():
    """Test the color-based freshness detection on available images."""
    
    print("=" * 60)
    print("COLOR-BASED FRESHNESS DETECTION TEST")
    print("=" * 60)
    
    # Test images (use uploaded/camera images if they exist)
    test_images = [
        "uploaded_image.jpg",
        "camera_image.jpg",
        "temp_crop_1.jpg",
        "temp_crop_2.jpg",
        "temp_crop_3.jpg"
    ]
    
    tested = 0
    for img_path in test_images:
        if os.path.exists(img_path):
            print(f"\n📸 Testing: {img_path}")
            print("-" * 60)
            
            try:
                # Get color metrics
                metrics = analyze_color_features(img_path)
                print("\n🎨 Color Metrics:")
                print(f"  • Brightness (avg):  {metrics['avg_brightness']:.1f}")
                print(f"  • Saturation (avg):  {metrics['avg_saturation']:.1f}")
                print(f"  • Brown ratio:       {metrics['brown_ratio']:.2%}")
                print(f"  • Gray ratio:        {metrics['gray_ratio']:.2%}")
                print(f"  • Green intensity:   {metrics['green_intensity']:.1f}")
                
                # Get prediction
                label, confidence = predict_freshness(img_path)
                
                print(f"\n🔍 Prediction:")
                print(f"  • Label:      {label}")
                print(f"  • Confidence: {confidence:.1%}")
                
                # Interpretation
                if "Fresh" in label:
                    print("  ✅ This food appears fresh and safe to consume!")
                else:
                    print("  ⚠️  This food shows signs of staleness - check carefully!")
                
                tested += 1
                
            except Exception as e:
                print(f"❌ Error: {e}")
    
    if tested == 0:
        print("\n⚠️  No test images found.")
        print("Upload a food image in the app to test the detection!")
    else:
        print(f"\n✅ Successfully tested {tested} image(s)")
    
    print("\n" + "=" * 60)
    print("How it works:")
    print("• Analyzes brightness, saturation, and color distribution")
    print("• Fresh food: Bright, vibrant, colorful")
    print("• Stale food: Dull, brown/gray tones, faded")
    print("• Confidence range: 85-95% for realistic predictions")
    print("=" * 60)

if __name__ == "__main__":
    test_freshness_detection()
