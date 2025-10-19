# LawLens

LawLens is an intelligent legal assistant application that helps users understand and navigate legal information. It leverages OpenAI's GPT models to provide accurate and context-aware responses to legal queries while referencing relevant law sections.

## Features

- 🔍 Smart legal query processing
- 📚 Integration with legal database
- 💡 Contextual responses with relevant law section references
- 📊 Query logging for analysis
- 🔐 Environment-based configuration

## Project Structure

```
LawLens/
├── app.py             # Main application file
├── requirements.txt   # Project dependencies
├── data/             # Directory for legal database
└── logs/             # Query logs storage
    └── queries.csv
```

## Setup

1. Clone the repository
2. Create a virtual environment:
   ```
   python -m venv myenv
   ```
3. Activate the virtual environment:
   - Windows: `.\myenv\Scripts\activate`
   - Unix/MacOS: `source myenv/bin/activate`
4. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
5. Create a `.env` file with your OpenAI API key:
   ```
   OPENAI_API_KEY=your_api_key_here
   OPENAI_MODEL=gpt-4-mini  # or your preferred model
   ```

## Usage

1. Ensure your legal database is placed in the `data/` directory
2. Run the application:
   ```
   streamlit run app.py
   ```
3. Access the web interface through your browser
4. Enter your legal queries and receive AI-assisted responses with relevant law section references

## Dependencies

- streamlit
- openai
- python-dotenv
- pandas
- and other Python packages listed in `requirements.txt`

## Features in Detail

- **Smart Query Processing**: Analyzes user queries to understand legal context
- **Legal Database Integration**: Maintains a structured database of law sections
- **Contextual Responses**: Provides responses with references to relevant law sections
- **Query Logging**: Maintains logs of queries for analysis and improvement
- **Environment Configuration**: Flexible configuration through environment variables

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

Made with ❤️ by Priyanshu Roy