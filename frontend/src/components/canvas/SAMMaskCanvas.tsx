/**
 * SAM (Segment Anything Model) mask canvas component.
 * Allows users to click on an image to segment objects and extract embeddings.
 */

import { useState, useEffect, useRef } from 'react';
import { Stage, Layer, Image as KonvaImage, Circle, Rect } from 'react-konva';
import useImage from 'use-image';
import { segmentRegion, extractEmbedding } from '@/api/detection';
import type { Point, Box } from '@/types';

interface SAMMaskCanvasProps {
  imageUrl: string;
  onAccept: (embedding: number[]) => void;
  onError?: (error: string) => void;
}

export function SAMMaskCanvas({ imageUrl, onAccept, onError }: SAMMaskCanvasProps) {
  const [img] = useImage(imageUrl);
  const [loading, setLoading] = useState(false);
  const [segmenting, setSegmenting] = useState(false);
  const [point, setPoint] = useState<Point | null>(null);
  const [segmentedBox, setSegmentedBox] = useState<Box | null>(null);
  const [mask, setMask] = useState<boolean[][] | null>(null);
  const [maskImage, setMaskImage] = useState<HTMLImageElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  // Convert mask to image for visualization
  useEffect(() => {
    if (!mask || !img) return;

    const canvas = document.createElement('canvas');
    canvas.width = img.width;
    canvas.height = img.height;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Create mask overlay with transparency
    const imageData = ctx.createImageData(canvas.width, canvas.height);
    
    for (let y = 0; y < mask.length; y++) {
      for (let x = 0; x < mask[y].length; x++) {
        const idx = (y * canvas.width + x) * 4;
        if (mask[y][x]) {
          // Lime green with 50% opacity for masked regions
          imageData.data[idx] = 0;     // R
          imageData.data[idx + 1] = 255; // G
          imageData.data[idx + 2] = 0;   // B
          imageData.data[idx + 3] = 128; // A (50% opacity)
        } else {
          // Transparent for unmasked regions
          imageData.data[idx + 3] = 0;
        }
      }
    }

    ctx.putImageData(imageData, 0, 0);
    
    const maskImg = new Image();
    maskImg.src = canvas.toDataURL();
    maskImg.onload = () => setMaskImage(maskImg);
  }, [mask, img]);

  async function handleClick(evt: any) {
    const stage = evt.target.getStage();
    const p = stage.getPointerPosition();
    if (!p || !img) return;

    setPoint(p);
    setLoading(true);
    setSegmenting(true);
    setSegmentedBox(null);
    setMask(null);
    setMaskImage(null);

    try {
      // Fetch image as blob
      const blob = await fetch(imageUrl).then((r) => r.blob());

      // Scale coordinates from canvas (640x480) to actual image dimensions
      const scaleX = img.width / 640;
      const scaleY = img.height / 480;
      const scaledPoint = {
        x: Math.round(p.x * scaleX),
        y: Math.round(p.y * scaleY)
      };

      console.log(`Canvas click: (${p.x}, ${p.y}), Image dimensions: ${img.width}x${img.height}, Scaled point: (${scaledPoint.x}, ${scaledPoint.y})`);

      // Step 1: Call SAM segmentation endpoint with scaled coordinates
      const segmentData = await segmentRegion(blob, scaledPoint);
      
      // Scale box back to canvas coordinates for display
      const displayBox = {
        x: segmentData.box.x / scaleX,
        y: segmentData.box.y / scaleY,
        w: segmentData.box.w / scaleX,
        h: segmentData.box.h / scaleY
      };
      
      setSegmentedBox(displayBox);
      setMask(segmentData.mask);
      setSegmenting(false);
      
      // Step 2: Extract embedding from the segmented region (use original image coordinates)
      const file = new File([blob], 'image.jpg', { type: 'image/jpeg' });
      const embedData = await extractEmbedding(file, {
        x1: segmentData.box.x,
        y1: segmentData.box.y,
        x2: segmentData.box.x + segmentData.box.w,
        y2: segmentData.box.y + segmentData.box.h,
      });

      onAccept(embedData.embedding);
    } catch (error) {
      console.error('Error during segmentation/embedding:', error);
      onError?.(error instanceof Error ? error.message : 'Failed to segment and extract embedding');
    } finally {
      setLoading(false);
      setSegmenting(false);
    }
  }

  return (
    <div className="relative">
      {loading && (
        <div className="absolute inset-0 bg-black/40 text-white flex items-center justify-center z-10 rounded">
          <div className="flex flex-col items-center gap-2">
            <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
            <span>{segmenting ? 'Segmenting object…' : 'Extracting embedding…'}</span>
          </div>
        </div>
      )}

      <Stage width={640} height={480} onClick={handleClick} className="border rounded">
        <Layer>
          {img && <KonvaImage image={img} width={640} height={480} />}
          {maskImage && <KonvaImage image={maskImage} width={640} height={480} opacity={0.6} />}
          {point && <Circle x={point.x} y={point.y} radius={5} fill="red" stroke="white" strokeWidth={2} />}
          {segmentedBox && (
            <Rect
              x={segmentedBox.x}
              y={segmentedBox.y}
              width={segmentedBox.w}
              height={segmentedBox.h}
              stroke="lime"
              strokeWidth={2}
              dash={[5, 5]}
            />
          )}
        </Layer>
      </Stage>

      <p className="text-sm text-gray-600 mt-2">
        Click on an object in the image to segment and extract its embedding
      </p>
    </div>
  );
}
