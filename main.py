"""
Patient Journey Analytics - Main Execution Script
Entry point for running the complete patient journey analysis
"""

import os
import sys
from database_schema import create_database_schema, generate_sample_data
from analytics import PatientJourneyAnalytics
from real_data_loader import RealDataLoader

def main():
    """
    Main execution function for Patient Journey Analytics
    """
    print("=" * 80)
    print("🏥 PATIENT JOURNEY ANALYTICS SYSTEM")
    print("=" * 80)
    print()
    
    # Check if database exists, if not create it with real data
    db_path = "patient_journey.db"
    if not os.path.exists(db_path):
        print("📊 Creating database schema and loading real healthcare data...")
        create_database_schema(db_path)
        
        # Load real healthcare data instead of sample data
        loader = RealDataLoader(db_path)
        real_data = loader.download_public_healthcare_data()
        loader.load_real_data_to_database(real_data)
        
        print("✅ Database setup with real data complete!")
        print()
    else:
        print("📊 Using existing database...")
        print()
    
    # Initialize analytics
    print("🔍 Initializing Patient Journey Analytics...")
    analytics = PatientJourneyAnalytics(db_path)
    
    try:
        # Run complete analysis
        print("🚀 Running complete patient journey analysis...")
        print()
        results = analytics.run_complete_analysis()
        
        print()
        print("=" * 80)
        print("✅ ANALYSIS COMPLETE!")
        print("=" * 80)
        print()
        print("📁 Generated files:")
        print("   • patient_journey.db - SQLite database with patient data")
        print("   • patient_journey_funnel.png - Funnel chart visualization")
        print("   • patient_journey_analysis_with_charts.xlsx - Excel analysis report with embedded charts")
        print()
        print("💡 Key findings:")
        bottleneck_stage, bottleneck_percentage = results['bottleneck']
        print(f"   • Main bottleneck: {bottleneck_stage.replace('_', ' → ').title()}")
        print(f"   • Bottleneck drop-off: {bottleneck_percentage:.1f}%")
        print(f"   • Overall completion rate: {results['retention']['followups']:.1f}%")
        print()
        
    except Exception as e:
        print(f"❌ Error during analysis: {str(e)}")
        sys.exit(1)
    
    finally:
        # Clean up
        if hasattr(analytics, 'conn'):
            analytics.conn.close()

def run_quick_analysis():
    """
    Run a quick analysis without regenerating data
    """
    print("🔍 Running quick analysis on existing data...")
    analytics = PatientJourneyAnalytics()
    results = analytics.run_complete_analysis()
    return results

def regenerate_data():
    """
    Regenerate real healthcare data
    """
    print("🔄 Regenerating real healthcare data...")
    create_database_schema()
    
    # Load real healthcare data
    loader = RealDataLoader()
    real_data = loader.download_public_healthcare_data()
    loader.load_real_data_to_database(real_data)
    
    print("✅ Real data regeneration complete!")

if __name__ == "__main__":
    # Check command line arguments
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "quick":
            run_quick_analysis()
        elif command == "regenerate":
            regenerate_data()
        elif command == "help":
            print("Usage:")
            print("  python main.py           - Run full analysis (create DB if needed)")
            print("  python main.py quick     - Run analysis on existing DB")
            print("  python main.py regenerate - Regenerate real healthcare data")
            print("  python main.py help      - Show this help message")
        else:
            print(f"Unknown command: {command}")
            print("Use 'python main.py help' for usage information")
    else:
        # Default: run full analysis
        main()
