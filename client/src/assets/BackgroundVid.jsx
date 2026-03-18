const BackgroundVideo = ({ vidSource }) => (
  <video
    autoPlay
    loop
    muted
    playsInline
    className="fixed top-0 left-0 w-screen h-screen object-cover -z-10"
  >
    <source src={vidSource} type="video/mp4" />
  </video>
);

export const BackgroundVideo1 = () => <BackgroundVideo vidSource="/bgVID1.mp4" />;
export const BackgroundVideo2 = () => <BackgroundVideo vidSource="/bgVID2.mp4" />;