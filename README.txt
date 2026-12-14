ECOTRACK - HTML + JAVA + C++ PROJECT

FILES
- index.html: website structure
- style.css: responsive design and light/dark theme
- script.js: calculator, photo preview and browser fallback
- EcoTrackServer.java: Java web server and calculation API; stores calculation history in ecotrack_history.csv
- EcoTrackCalculator.cpp: standalone C++ calculation module
- README.txt: setup guide

RUN THE WEBSITE (Java backend)
1. Install a JDK (Java 11 or newer).
2. Keep all project files in the same folder.
3. Open a terminal/command prompt in this folder.
4. Compile:
   javac --add-modules jdk.httpserver EcoTrackServer.java
5. Run:
   java --add-modules jdk.httpserver EcoTrackServer
6. Open http://localhost:8080 in your browser.

RUN C++ CALCULATOR (optional standalone module)
With g++ installed:
   g++ -std=c++17 -O2 EcoTrackCalculator.cpp -o ecotrack_cpp

Example:
   ./ecotrack_cpp 2 75 4 12 1 1500 1 100 6 7

On Windows, run ecotrack_cpp.exe instead of ./ecotrack_cpp.

FEATURES
- Responsive EcoTrack dashboard
- Appliance electricity estimate (fan, light, AC, TV)
- Monthly kWh, estimated bill, CO2 and achievement level
- Java API and CSV calculation history
- Camera/photo selection and local preview
- Dark/light theme
- Browser-side fallback when Java server is not running
- C++ standalone calculation module

IMPORTANT NOTES
- The calculator applies the same daily usage hours to all listed appliances.
- It estimates 30 days per month and uses an illustrative 0.7 kg CO2/kWh factor.
- Electricity rates and emissions factors vary by location and provider.
- The camera/photo feature only previews a user-selected or captured image. It does not read meter numbers automatically.
- Camera access is controlled by the browser. HTTPS or localhost is generally required.
- This is an educational demonstration, not a real billing or emissions audit.
- The C++ file is included as a separate calculation module; the Java web server does not automatically compile or call it.

DESIGN UPDATE
The website styling has been refreshed using the user's inspiration images as broad visual direction: playful editorial layout, warm cream backgrounds, sage/mint greens, burgundy/rose accents, rounded cards, botanical motifs and whimsical decorative shapes. The design is original and does not reproduce the reference sites.

ANIMATION UPDATE
- Animated rainbow-like decorative curves in the hero section
- Floating hero illustration and gently moving planet/sun
- Twinkling decorative stars and flower
- Soft scroll reveal for sections and cards
- Hover movement on cards and buttons
- Respects the visitor's reduced-motion accessibility setting
The animation is an original CSS/JavaScript interpretation of the visual direction, not a reproduction of a source video.
