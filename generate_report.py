from backend.core.forensic_pipeline_advanced import AdvancedForensicAnalyzer

analyzer = AdvancedForensicAnalyzer("sample/2020JimmyWilson.E01", use_demo=False)
success = analyzer.run_complete_analysis(
    "forensic_report_advanced.json", 
    "summary.txt", 
    "timeline.txt", 
    "extensions.txt"
)
print("SUCCESS:", success)
