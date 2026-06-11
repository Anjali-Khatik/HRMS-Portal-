const agentConfig = {
  performance: {
    icon: "📈",
    title: "Performance Agent",
  },
  onboarding: {
    icon: "🚀",
    title: "Onboarding Agent",
  },
  offboarding: {
    icon: "👋",
    title: "Offboarding Agent",
  },
  recruitment: {
    icon: "🎯",
    title: "Recruitment Agent",
  },
  knowledge: {
    icon: "📚",
    title: "Knowledge Agent",
  },
};

interface Props {
  agent: string;
}

export default function AgentBadge({ agent }: Props) {

  const config =
    agentConfig[agent as keyof typeof agentConfig] || {
      icon: "🤖",
      title: "HR Copilot",
    };

  return (
    <div className="inline-flex items-center gap-2 rounded-full bg-zinc-800 px-4 py-2 text-sm text-white mb-2">
      <span>{config.icon}</span>
      <span>{config.title}</span>
    </div>
  );
}