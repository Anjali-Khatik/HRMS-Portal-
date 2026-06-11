interface Props {
  onSelect: (text: string) => void;
}

export default function PromptSuggestions({
  onSelect,
}: Props) {
  const prompts = [
    "Am I promotion ready?",
    "Generate onboarding plan",
    "What assets should I return?",
    "Rank candidates",
    "What is leave policy?",
  ];

  return (
    <div className="flex flex-wrap gap-2 mb-8">
      {prompts.map((prompt) => (
        <button
          key={prompt}
          onClick={() => onSelect(prompt)}
          className="border rounded-full px-4 py-2 hover:bg-zinc-100"
        >
          {prompt}
        </button>
      ))}
    </div>
  );
}