# Google AI Studio Narrator MCP

Remote MCP server using the Gemini API TTS model. It exposes:
- `generate_narration`: creates WAV/audio using a selected preset voice and narration direction.
- `narrator_presets`: returns example preset voice names.

## Deploy on Render
1. Upload all files in this folder to your GitHub repository root.
2. In Render, create a Web Service from that GitHub repository. Choose Docker.
3. Add `GEMINI_API_KEY` as an environment variable in Render. Never commit the key to GitHub.
4. Keep `GEMINI_TTS_MODEL=gemini-3.8-flash-tts` if available to your API key. If unavailable, try `gemini-2.5-flash-preview-tts`.
5. Deploy. The remote MCP URL is `https://YOUR-SERVICE.onrender.com/mcp`.
6. Add that URL in Claude > Settings/Customize > Connectors > Add custom connector.

## Notes
- The MCP URL is not the Google AI Studio website URL. This server calls the Gemini API using your API key.
- The API key must be stored as a secret environment variable on the host, not in GitHub or Claude's URL field.
- API model access, quotas, and pricing depend on your Google AI Studio project. Check current pricing and availability.
- Preset TTS voice is not an exact clone of another person's voice. Voice replication features, if available, are separate and require proper permission.
- Free hosting can sleep or have limits. For reliable use, consider an always-on host.
