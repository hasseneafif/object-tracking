# Object Tracking System

An application for tracking objects in videos using advanced computer vision. Perfect for analyzing motion, studying behavior patterns, or just having fun following objects across frames!

## Features

- **Interactive Tracking**: Click and drag to select any object in your video
- **Real-time Processing**: Smooth 30fps tracking with visual feedback
- **Motion Analysis**: Automatic velocity calculations and path visualization
- **Beautiful UI**: Modern dark theme with intuitive controls
- **Video Support**: Works with MP4 and other common video formats
- **Statistics Dashboard**: Live tracking metrics and performance data

## Tech Stack

- **Python 3.8+** - The core language powering everything
- **OpenCV** - Computer vision library with CSRT tracking algorithm
- **PyQt5** - Modern GUI framework for the desktop interface
- **NumPy** - High-performance numerical computing
- **Pandas** - Data manipulation for tracking statistics


### Installation

1. **Clone or download** this repository to your local machine

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python main.py
   ```

That's it! The application window will open, ready for your videos.

## How to Use

1. **Load a Video**: Click the "LOAD VIDEO" button and select your MP4 file
2. **Select Object**: Use your mouse to draw a rectangle around the object you want to track
3. **Watch & Analyze**: Hit play and see the magic happen!
4. **View Stats**: Check the right panel for velocity, position, and tracking confidence
5. **Control Playback**: Use the controls to pause, rewind, or adjust speed


## What Makes This Special

- **CSRT Algorithm**: Uses OpenCV's most accurate tracking algorithm for reliable object following
- **Human-Centric Design**: Built with usability in mind - no complex setup required
- **Performance Optimized**: Efficient frame processing for smooth real-time tracking
- **Extensible**: Clean code structure makes it easy to add new features

## Troubleshooting

**App won't start?**
- Make sure you have Python 3.8+ installed
- Try `pip install --upgrade pip` then reinstall requirements

**Video not loading?**
- Check if the video file isn't corrupted
- Supported formats: MP4, AVI, MOV, and most OpenCV-compatible formats

**Tracking not working well?**
- Try selecting a more distinctive object (good contrast, unique colors)
- Avoid fast-moving objects initially
- The CSRT algorithm works best with consistent lighting

## Contributing

Found a bug or have a feature idea? Feel free to:
- Open an issue on GitHub
- Submit a pull request
- Share your tracking results!

This project is open-source. Feel free to use, modify, and distribute as you see fit.