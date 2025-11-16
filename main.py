# main.py - Egyptian Produce AI System with CrewAI

import asyncio
import os
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

# CrewAI imports
from crewai import Crew, Process
import google.generativeai as genai

# Import agents
from agents.search_agent import create_search_agent
from agents.scraper_agent import create_scraper_agent
from agents.structurer_agent import create_structurer_agent
from agents.predictor_agent import create_predictor_agent
from agents.history_agent import create_history_agent

# Import tasks
from tasks.search_task import create_search_task
from tasks.scraper_task import create_scraper_task
from tasks.structurer_task import create_structurer_task
from tasks.predictor_task import create_predictor_task
from tasks.history_task import create_history_task


class EgyptianProduceAI:
    """Main orchestrator for the Egyptian Produce AI System using CrewAI."""
    
    def __init__(self):
        """Initialize the Egyptian Produce AI system."""
        self.setup_directories()
        self.configure_llm()
        self.initialize_crew()
    
    def setup_directories(self):
        """Create necessary directories for the system."""
        directories = [
            'data/raw',
            'data/processed', 
            'data/predictions',
            'data/historical',
            'data/results'
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
        
        print("✅ Directory structure created")
    
    def configure_llm(self):
        """Configure the Gemini LLM."""
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            raise ValueError("❌ GOOGLE_API_KEY environment variable is required")
        
        genai.configure(api_key=api_key)
        print("✅ Gemini LLM configured")
    
    def initialize_crew(self):
        """Initialize all agents and their tasks."""
        print("🔧 Initializing CrewAI agents and tasks...")
        
        # Create agents
        self.search_agent = create_search_agent()
        self.scraper_agent = create_scraper_agent()
        self.structurer_agent = create_structurer_agent()
        self.predictor_agent = create_predictor_agent()
        self.history_agent = create_history_agent()
        
        # Create tasks with proper dependencies
        self.search_task = create_search_task(self.search_agent)
        self.scraper_task = create_scraper_task(self.scraper_agent, context=[self.search_task])
        self.structurer_task = create_structurer_task(self.structurer_agent, context=[self.scraper_task])
        self.predictor_task = create_predictor_task(self.predictor_agent, context=[self.structurer_task])
        self.history_task = create_history_task(self.history_agent, context=[self.structurer_task, self.predictor_task])
        
        # Create the crew
        self.crew = Crew(
            agents=[
                self.search_agent,
                self.scraper_agent, 
                self.structurer_agent,
                self.predictor_agent,
                self.history_agent
            ],
            tasks=[
                self.search_task,
                self.scraper_task,
                self.structurer_task, 
                self.predictor_task,
                self.history_task
            ],
            process=Process.sequential,  # Sequential execution
            verbose=True,
            memory=False  # Disable memory to avoid embedder issues for now
        )
        
        print("✅ CrewAI system initialized")
    
    async def run_pipeline(self) -> Dict[str, Any]:
        """Run the complete Egyptian Produce AI pipeline."""
        print("\n🌍 Starting Egyptian Fruits & Vegetables AI System")
        print("=" * 60)
        
        start_time = datetime.now()
        
        try:
            # Execute the crew workflow
            print("🚀 Executing CrewAI workflow...")
            result = self.crew.kickoff()
            
            # Process results
            execution_time = (datetime.now() - start_time).total_seconds()
            
            summary = {
                "pipeline_status": "completed",
                "execution_time_seconds": execution_time,
                "timestamp": datetime.now().isoformat(),
                "crew_result": str(result),
                "tasks_completed": len(self.crew.tasks),
                "agents_involved": len(self.crew.agents)
            }
            
            # Save summary
            summary_file = f"data/results/pipeline_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2, ensure_ascii=False)
            
            print(f"\n✅ Pipeline completed successfully in {execution_time:.2f} seconds")
            print(f"📄 Summary saved to: {summary_file}")
            
            return summary
            
        except Exception as e:
            error_summary = {
                "pipeline_status": "failed",
                "error": str(e),
                "execution_time_seconds": (datetime.now() - start_time).total_seconds(),
                "timestamp": datetime.now().isoformat()
            }
            
            print(f"❌ Pipeline failed: {e}")
            return error_summary
    
    def run_specific_task(self, task_name: str) -> Dict[str, Any]:
        """Run a specific task independently."""
        task_mapping = {
            "search": (self.search_agent, self.search_task),
            "scrape": (self.scraper_agent, self.scraper_task),
            "structure": (self.structurer_agent, self.structurer_task),
            "predict": (self.predictor_agent, self.predictor_task),
            "history": (self.history_agent, self.history_task)
        }
        
        if task_name not in task_mapping:
            return {"error": f"Unknown task: {task_name}"}
        
        try:
            agent, task = task_mapping[task_name]
            
            # Create a mini crew for single task
            mini_crew = Crew(
                agents=[agent],
                tasks=[task],
                process=Process.sequential,
                verbose=True
            )
            
            result = mini_crew.kickoff()
            
            return {
                "task": task_name,
                "status": "completed",
                "result": str(result),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "task": task_name,
                "status": "failed", 
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status and configuration."""
        return {
            "system_name": "Egyptian Produce AI System",
            "version": "1.0.0",
            "agents_count": 5,
            "tasks_count": 5,
            "llm_model": "gemini-2.0-flash",
            "data_directories": [
                "data/raw",
                "data/processed", 
                "data/predictions",
                "data/historical",
                "data/results"
            ],
            "environment_check": {
                "google_api_key": bool(os.getenv('GOOGLE_API_KEY')),
                "serper_api_key": bool(os.getenv('SERPER_API_KEY'))
            },
            "timestamp": datetime.now().isoformat()
        }


async def main():
    """Main execution function."""
    print("🤖 Initializing Egyptian Produce AI System...")
    
    # Check required environment variables
    required_vars = ['GOOGLE_API_KEY']
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {missing_vars}")
        print("💡 Please set the following:")
        print("   - GOOGLE_API_KEY: Get from https://aistudio.google.com/")
        print("   - SERPER_API_KEY: Get from https://serper.dev/ (optional for search)")
        return
    
    try:
        # Initialize the system
        system = EgyptianProduceAI()
        
        # Show system status
        status = system.get_system_status()
        print(f"📋 System Status: {json.dumps(status, indent=2)}")
        
        # Run the complete pipeline
        results = await system.run_pipeline()
        
        # Display final summary
        print("\n" + "="*60)
        print("🎉 EGYPTIAN PRODUCE AI SYSTEM COMPLETED!")
        print("="*60)
        print(f"📊 Pipeline Status: {results.get('pipeline_status')}")
        print(f"⏱️  Execution Time: {results.get('execution_time_seconds', 0):.2f} seconds")
        print(f"🤖 Agents Used: {results.get('agents_involved', 0)}")
        print(f"✅ Tasks Completed: {results.get('tasks_completed', 0)}")
        
        if results.get('pipeline_status') == 'completed':
            print("\n📁 Check the following directories for outputs:")
            print("   - data/raw/ - Raw scraped data")
            print("   - data/processed/ - Clean structured data")
            print("   - data/predictions/ - Market forecasts")
            print("   - data/historical/ - Historical analysis")
            print("   - data/results/ - Pipeline summaries")
        
    except Exception as e:
        print(f"💥 System initialization failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())