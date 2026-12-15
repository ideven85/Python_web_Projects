import gymnasium as gym

def query_environment(name):
    env = gym.make(name)
    spec = gym.spec(name)
    print(f"Action Space: {env.action_space}")
    print(f"Observation Space: {env.observation_space}")
    print(f"Max Episode Steps:{spec.max_episode_steps}")
    print(f"Nondeterministic: {spec.nondeterministic}")
    print(f"Reward Range: {list(env.metadata.items())}")
    print(f"Reward Threshold: {spec.reward_threshold}")





def main():
    query_environment('CarRacing-v3')


if __name__ == '__main__':
    main()