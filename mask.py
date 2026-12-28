import sys
from pathlib import Path

import tensorflow as tf
from PIL import Image, ImageDraw, ImageFont
from transformers import AutoTokenizer, TFBertForMaskedLM

MODEL = "bert-base-uncased"
K = 3
GRID_SIZE = 40
PIXELS_PER_WORD = 200

# Resolve the font relative to this script, so the program works from any folder.
FONT_PATH = Path(__file__).resolve().parent / "assets" / "fonts" / "OpenSans-Regular.ttf"
FONT = ImageFont.truetype(str(FONT_PATH), 28)


def main():
    text = input("Text: ")

    tokenizer = AutoTokenizer.from_pretrained(MODEL)
    inputs = tokenizer(text, return_tensors="tf")

    mask_token_index = get_mask_token_index(tokenizer.mask_token_id, inputs)
    if mask_token_index is None:
        sys.exit(f"Input must include mask token {tokenizer.mask_token}.")

    model = TFBertForMaskedLM.from_pretrained(MODEL)
    result = model(**inputs, output_attentions=True, training=False)

    mask_token_logits = result.logits[0, mask_token_index]
    top_tokens = tf.math.top_k(mask_token_logits, K).indices.numpy()

    for token_id in top_tokens:
        predicted_word = tokenizer.decode([int(token_id)]).strip()
        print(text.replace(tokenizer.mask_token, predicted_word))

    visualize_attentions(inputs.tokens(), result.attentions)


def get_mask_token_index(mask_token_id, inputs):
    """
    Return the position of the first mask token, or None if there is no mask.
    """
    input_ids = inputs["input_ids"]
    if hasattr(input_ids, "numpy"):
        input_ids = input_ids.numpy()
    input_ids = input_ids[0].tolist()

    try:
        return input_ids.index(mask_token_id)
    except ValueError:
        return None


def get_color_for_attention_score(attention_score):
    """
    Convert an attention score to a grayscale RGB color.
    Higher scores are lighter; all channels are between 0 and 255.
    """
    score = float(attention_score)
    score = max(0.0, min(1.0, score))
    shade = int(round(score * 255))
    return (shade, shade, shade)


def visualize_attentions(tokens, attentions):
    """
    Save one attention diagram for every layer and every attention head.
    Layer and head filenames are numbered starting at 1.
    """
    if attentions is None:
        raise ValueError("The model did not return attention weights.")

    for layer_index, layer_attention in enumerate(attentions, start=1):
        # Shape: (batch_size, number_of_heads, sequence_length, sequence_length)
        weights = layer_attention[0]
        if hasattr(weights, "numpy"):
            weights = weights.numpy()

        for head_index in range(weights.shape[0]):
            generate_diagram(
                layer_index,
                head_index + 1,
                tokens,
                weights[head_index]
            )


def generate_diagram(layer_number, head_number, tokens, attention_weights):
    """Generate and save a diagram for one attention head."""
    image_size = GRID_SIZE * len(tokens) + PIXELS_PER_WORD
    img = Image.new("RGBA", (image_size, image_size), "black")
    draw = ImageDraw.Draw(img)

    for i, token in enumerate(tokens):
        token_image = Image.new("RGBA", (image_size, image_size), (0, 0, 0, 0))
        token_draw = ImageDraw.Draw(token_image)
        token_draw.text(
            (image_size - PIXELS_PER_WORD, PIXELS_PER_WORD + i * GRID_SIZE),
            token,
            fill="white",
            font=FONT
        )
        token_image = token_image.rotate(90)
        img.paste(token_image, mask=token_image)

        _, _, width, _ = draw.textbbox((0, 0), token, font=FONT)
        draw.text(
            (PIXELS_PER_WORD - width, PIXELS_PER_WORD + i * GRID_SIZE),
            token,
            fill="white",
            font=FONT
        )

    for i in range(len(tokens)):
        y = PIXELS_PER_WORD + i * GRID_SIZE
        for j in range(len(tokens)):
            x = PIXELS_PER_WORD + j * GRID_SIZE
            color = get_color_for_attention_score(attention_weights[i][j])
            draw.rectangle((x, y, x + GRID_SIZE, y + GRID_SIZE), fill=color)

    filename = f"Attention_Layer{layer_number}_Head{head_number}.png"
    img.save(filename)


if __name__ == "__main__":
    main()
