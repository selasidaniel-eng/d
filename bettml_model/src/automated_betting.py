"""Main automated betting script - integrates bot with prediction model."""

import os
import sys
import logging
from pathlib import Path

# Setup paths
sys.path.insert(0, os.path.dirname(__file__))

from config import MODEL_PATH, DATA_RAW_DIR
from bot_manager import BotManager
from predict import predict_on_screenshot
from ocr_extractor import FixtureExtractor

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AutomatedBettingSystem:
    """
    Complete automated betting system that:
    1. Uses prediction model to identify promising fixtures
    2. Places bets via bot on high-confidence predictions
    3. Monitors results and captures screenshots
    4. Organizes results for model retraining
    """
    
    def __init__(self, model=None, username=None, password=None):
        """
        Initialize automated betting system.
        
        Args:
            model: Trained TensorFlow/Keras model (loads from disk if None)
            username: SportyBet username
            password: SportyBet password
        """
        self.model = model
        self.bot_manager = BotManager(username, password)
        self.extractor = FixtureExtractor()
        self.logger = logger
    
    def demo_mode(self, num_iterations=3):
        """
        Run demo without real betting to test integration.
        
        Args:
            num_iterations: Number of demo cycles
        """
        print("\n" + "="*60)
        print("AUTOMATED BETTING SYSTEM - DEMO MODE")
        print("="*60)
        print("""
This demo shows how the complete system works:
1. Bot logs in and navigates to instant virtuals
2. Takes screenshots of fixtures
3. Extracts fixtures using OCR
4. Makes predictions
5. Captures and labels results

NO REAL BETS ARE PLACED IN DEMO MODE
        """)
        print("="*60)
        
        for iteration in range(num_iterations):
            print(f"\n--- Demo Iteration {iteration + 1} ---")
            
            # Simulate screenshot capture
            fixture_data = {
                'team1': f'Team A {iteration}',
                'team2': f'Team B {iteration}',
                'odds': [2.0, 1.5, 3.0],
                'id': iteration
            }
            
            print(f"Fixture: {fixture_data['team1']} vs {fixture_data['team2']}")
            print(f"Available odds: {fixture_data['odds']}")
            
            # Example predictions (in real system, would come from model)
            predictions = {
                'Over1.5': 0.75,
                'Under1.5': 0.25,
                'Team1Win': 0.65,
                'Team2Win': 0.20,
                'Draw': 0.15,
                'BTTS_Yes': 0.70,
                'BTTS_No': 0.30
            }
            
            # Find highest confidence prediction
            best_prediction = max(predictions.items(), key=lambda x: x[1])
            print(f"Best prediction: {best_prediction[0]} ({best_prediction[1]:.2%} confidence)")
            
            if best_prediction[1] > 0.60:  # Only bet on high confidence
                print(f"✓ Confidence threshold met - would place bet")
            else:
                print(f"✗ Confidence too low - skipping bet")
            
            print("\nIn real mode:")
            print("- Bot would place the bet")
            print("- Monitor result (~5 minutes for instant virtual)")
            print("- Capture and organize screenshot")
            print("- Ready for retraining")
    
    def run_with_real_account(self, num_betting_cycles=1, min_confidence=0.70):
        """
        Run system with real SportyBet account.
        
        WARNING: This places REAL bets with REAL money
        
        Args:
            num_betting_cycles: Number of betting cycles to run
            min_confidence: Minimum model confidence to place bet (0-1)
        """
        print("\n" + "="*60)
        print("⚠️  REAL BETTING MODE - REAL MONEY AT RISK ⚠️")
        print("="*60)
        
        # Confirm with user
        print(f"""
About to start real betting with minimum confidence: {min_confidence:.0%}

This system will:
1. Place real bets using real money
2. Monitor live matches
3. Capture results as screenshots
4. Organize for retraining

CONFIRM: Type 'yes' to proceed, anything else to cancel
        """)
        
        response = input("> ").strip().lower()
        if response != 'yes':
            print("Cancelled")
            return
        
        try:
            if not self.bot_manager.start_bot(headless=True):
                print("Failed to start bot")
                return
            
            self.logger.info("Real betting system started")
            
            # Placeholder for actual betting logic
            # In production, this would:
            # 1. Monitor available instant virtual matches
            # 2. Get current screenshot of fixtures
            # 3. Use OCR to extract fixture details
            # 4. Run prediction model
            # 5. Place bets on high-confidence predictions
            # 6. Monitor results
            # 7. Organize screenshots
            
            for cycle in range(num_betting_cycles):
                self.logger.info(f"Betting cycle {cycle + 1}/{num_betting_cycles}")
                
                # This would be implemented with actual fixture monitoring
                # Placeholder shown below
                print(f"\nCycle {cycle + 1}: Monitoring instant virtuals...")
                print("(Actual implementation would integrate real fixture data)")
        
        except Exception as e:
            self.logger.error(f"Error in real betting: {e}")
        finally:
            self.bot_manager.stop_bot()
    
    def interactive_mode(self):
        """Interactive mode - manual control with bot support."""
        print("\n" + "="*60)
        print("AUTOMATED BETTING SYSTEM - INTERACTIVE MODE")
        print("="*60)
        
        if not self.bot_manager.start_bot(headless=False):
            print("Failed to start bot. Ensure Chrome driver is available.")
            return
        
        try:
            while True:
                print("\nOptions:")
                print("1. Place manual bet with bot")
                print("2. Monitor result")
                print("3. Review pending results (label for training)")
                print("4. View statistics")
                print("5. Exit")
                
                choice = input("> ").strip()
                
                if choice == "1":
                    print("\n--- Place Bet ---")
                    odds = float(input("Enter odds (e.g., 2.0): "))
                    amount = float(input("Enter amount: "))
                    
                    self.bot_manager.bot.place_bet(odds=odds, amount=amount)
                
                elif choice == "2":
                    match_id = input("Enter match ID: ")
                    result = self.bot_manager.bot.monitor_result(match_id, timeout=300)
                    if result:
                        print(f"Result captured: {result}")
                
                elif choice == "3":
                    pending = self.bot_manager.get_pending_results()
                    if not pending:
                        print("No pending results")
                    else:
                        for p in pending:
                            print(f"\nFile: {p['filename']}")
                            is_correct = input("Correct prediction? (yes/no/skip): ").lower()
                            
                            if is_correct == 'yes':
                                self.bot_manager.process_result(
                                    {'screenshot': p['filename'], 'match_id': 'manual'},
                                    prediction_correct=True
                                )
                                print("✓ Organized to sure_hit folder")
                            elif is_correct == 'no':
                                self.bot_manager.process_result(
                                    {'screenshot': p['filename'], 'match_id': 'manual'},
                                    prediction_correct=False
                                )
                                print("✓ Organized to not_sure_hit folder")
                
                elif choice == "4":
                    stats = self.bot_manager.get_statistics()
                    print(f"\nTotal bets: {stats['total_bets']}")
                    print(f"Total results: {stats['total_results']}")
                    print(f"Win rate: {stats['win_rate']:.1%}")
                    print(f"Sure hit samples: {stats['training_data_ready']['sure_hit']}")
                    print(f"Not sure hit samples: {stats['training_data_ready']['not_sure_hit']}")
                
                elif choice == "5":
                    break
        
        finally:
            self.bot_manager.stop_bot()
            print("\nSession closed")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Automated Betting System')
    parser.add_argument('--mode', choices=['demo', 'interactive', 'real'], default='demo',
                       help='Operation mode')
    parser.add_argument('--username', help='SportyBet username')
    parser.add_argument('--password', help='SportyBet password')
    parser.add_argument('--min-confidence', type=float, default=0.70,
                       help='Minimum confidence for real bets')
    parser.add_argument('--headless', action='store_true',
                       help='Run browser in headless mode')
    
    args = parser.parse_args()
    
    system = AutomatedBettingSystem(
        username=args.username or os.getenv('SPORTYBET_USERNAME'),
        password=args.password or os.getenv('SPORTYBET_PASSWORD')
    )
    
    if args.mode == 'demo':
        system.demo_mode(num_iterations=3)
    
    elif args.mode == 'interactive':
        system.interactive_mode()
    
    elif args.mode == 'real':
        print("\n⚠️  REAL BETTING MODE ⚠️")
        print("This will place REAL bets with REAL MONEY")
        confirm = input("Type 'I understand the risks' to continue: ")
        if confirm == 'I understand the risks':
            system.run_with_real_account(min_confidence=args.min_confidence)
        else:
            print("Cancelled")


if __name__ == "__main__":
    main()
