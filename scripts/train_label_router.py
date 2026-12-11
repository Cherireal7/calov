"""MLX LoRA entry point with a checked assistant-completion mask.

The upstream default mask includes Qwen's fixed empty thinking block. Here the
masked prefix includes that same block, matching inference with thinking off.
No installed packages or downloaded model files are modified.
"""
from mlx_lm.tuner.datasets import ChatDataset
from mlx_lm import lora

def completion_only(self,datum):
    messages=datum[self.chat_key]
    if not messages or messages[-1]['role']!='assistant':raise ValueError('Expected a final assistant completion')
    options={'tools':datum.get('tools'),'return_dict':False,'enable_thinking':False}
    tokens=self.tokenizer.apply_chat_template(messages,**options)
    prefix=self.tokenizer.apply_chat_template(messages[:-1],add_generation_prompt=True,**options)
    if tokens[:len(prefix)]!=prefix:raise ValueError('Training and inference prefixes differ')
    if len(tokens)<=len(prefix):raise ValueError('No target completion tokens')
    return tokens,len(prefix)

def main():
    ChatDataset.process=completion_only
    lora.main()

if __name__=='__main__':main()
