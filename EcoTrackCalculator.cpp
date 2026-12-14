#include <iostream>
#include <iomanip>
#include <string>
using namespace std;

// Standalone C++ calculation module for the EcoTrack project.
// Usage: ./ecotrack_cpp fans fanWatts lights lightWatts acs acWatts tvs tvWatts hours rate
int main(int argc, char* argv[]) {
    if (argc != 11) {
        cout << "Usage: ecotrack_cpp fans fanWatts lights lightWatts acs acWatts tvs tvWatts hours rate\n";
        return 1;
    }
    try {
        double fans=stod(argv[1]), fanWatts=stod(argv[2]);
        double lights=stod(argv[3]), lightWatts=stod(argv[4]);
        double acs=stod(argv[5]), acWatts=stod(argv[6]);
        double tvs=stod(argv[7]), tvWatts=stod(argv[8]);
        double hours=stod(argv[9]), rate=stod(argv[10]);
        if (fans<0 || lights<0 || acs<0 || tvs<0 || hours<0 || hours>24 ||
            fanWatts<0 || lightWatts<0 || acWatts<0 || tvWatts<0 || rate<0) {
            cerr << "Values must be non-negative and hours must be at most 24.\n";
            return 1;
        }
        double totalWatts=fans*fanWatts+lights*lightWatts+acs*acWatts+tvs*tvWatts;
        double kwh=totalWatts*hours*30/1000.0;
        double bill=kwh*rate, co2=kwh*0.7;
        string level=kwh<100?"Green starter":kwh<250?"Eco explorer":
                     kwh<450?"Energy mindful":"Power saver challenge";
        cout << fixed << setprecision(2);
        cout << "Monthly energy: " << kwh << " kWh\n";
        cout << "Estimated bill: Rs. " << bill << "\n";
        cout << "Estimated CO2: " << co2 << " kg\n";
        cout << "Eco level: " << level << "\n";
    } catch (...) {
        cerr << "Please enter valid numeric arguments.\n";
        return 1;
    }
    return 0;
}
