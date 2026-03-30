import React, { useState } from "react";
import { Container, Box, Tabs, Tab } from "@mui/material";
import Header from "./components/Header";
import SingleClassifyPage from "./pages/SingleClassifyPage";
import BatchClassifyPage from "./pages/BatchClassifyPage";

export default function App() {
  const [tab, setTab] = useState(0);
  return (
    <>
      <Header />
      <Container maxWidth="md" sx={{ py: 4 }}>
        <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ mb: 3 }}>
          <Tab label="Single Image" />
          <Tab label="Batch Images" />
        </Tabs>
        <Box>{tab === 0 ? <SingleClassifyPage /> : <BatchClassifyPage />}</Box>
      </Container>
    </>
  );
}
