from src.agent.orchestrator import create_team

def print_welcome():
    """Print welcome message and instructions."""
    print("=" * 60)
    print("🤖 Welcome to AgentBase Interactive Chat!")
    print("=" * 60)
    print("Available agents:")
    print("  • OlistDataAnalyst - For e-commerce and data analysis questions")
    print("  • GeneralAssistant - For general knowledge and conversations")
    print()
    print("Commands:")
    print("  • Type your question and press Enter")
    print("  • Type 'quit', 'exit', or 'bye' to exit")
    print("  • Type 'help' to see this message again")
    print("=" * 60)
    print()

def print_help():
    """Print help message."""
    print("\n" + "=" * 40)
    print("📖 Help")
    print("=" * 40)
    print("• Ask any question and the system will route it to the appropriate agent")
    print("• E-commerce questions go to OlistDataAnalyst")
    print("• General questions go to GeneralAssistant")
    print("• Type 'quit', 'exit', or 'bye' to exit")
    print("=" * 40 + "\n")

def should_exit(user_input: str) -> bool:
    """Check if user wants to exit."""
    exit_commands = ['quit', 'exit', 'bye', 'q']
    return user_input.lower().strip() in exit_commands

def chat_loop():
    """Main chat loop for interactive conversation."""
    team = create_team(debug_mode=False)
    
    print_welcome()
    
    conversation_count = 0
    
    try:
        while True:
            # Get user input
            try:
                user_input = input("💬 You: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n\n👋 Goodbye!")
                break
            
            # Handle empty input
            if not user_input:
                print("Please enter a question or command.")
                continue
            
            # Handle exit commands
            if should_exit(user_input):
                print("\n👋 Goodbye!")
                break
            
            # Handle help command
            if user_input.lower() == 'help':
                print_help()
                continue
            
            # Process the question
            try:
                print("\n🤔 Processing your question...")
                response = team.run(user_input)
                
                print(f"\n🤖 Agent: {response.content.answer}")
                
                conversation_count += 1
                
                # Add some spacing between conversations
                if conversation_count > 0:
                    print("\n" + "-" * 50 + "\n")
                    
            except Exception as e:
                print(f"\n❌ Error processing your question: {str(e)}")
                print("Please try again or type 'help' for assistance.\n")
                
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
